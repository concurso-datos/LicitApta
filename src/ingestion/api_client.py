"""Cliente HTTP para la API SODA2 de SECOP II (dataset p6dx-8zbt).

Responsabilidades:
- Autenticación opcional vía ``X-App-Token`` (PRD 7.3).
- Timeouts configurables y reintentos con backoff exponencial + jitter (PRD 11.2).
- Consultas SoQL: conteo total, metadatos de columnas y páginas de datos.
- Paginación estable por cursor de sistema ``:id`` (validado en Milestone 1:
  ``:id`` es un token string ordenable, se filtra con ``:id > 'row-...'``).
"""

from __future__ import annotations

from typing import Any

import requests
from tenacity import (
    retry,
    retry_if_exception_type,
    stop_after_attempt,
    wait_exponential_jitter,
)

from utils.config import ApiConfig
from utils.logging_config import get_logger

logger = get_logger("ingestion.api_client")


class SocrataApiError(RuntimeError):
    """Error definitivo (no reintentable) al consultar la API SODA2 (ej. 4xx)."""


class TransientApiError(SocrataApiError):
    """Error transitorio (reintentable): 429, 5xx o respuesta no-JSON."""


# Excepciones transitorias que justifican reintento (fallos de red / 5xx / 429).
_RETRYABLE = (
    requests.exceptions.ConnectionError,
    requests.exceptions.Timeout,
    requests.exceptions.ChunkedEncodingError,
    TransientApiError,
)


class SocrataClient:
    """Cliente ligero para el recurso SODA2 y su endpoint de metadatos."""

    def __init__(self, config: ApiConfig, session: requests.Session | None = None) -> None:
        self._cfg = config
        self._session = session or requests.Session()
        headers = {"Accept": "application/json", "User-Agent": "LicitApta/0.1 (ingestion)"}
        if config.app_token:
            headers["X-App-Token"] = config.app_token
            logger.info("App Token de Socrata detectado; se usará para las peticiones.")
        else:
            logger.warning(
                "SOCRATA_APP_TOKEN ausente: la API aplicará throttling agresivo. "
                "Recomendado para backfill completo (PRD 7.3)."
            )
        self._session.headers.update(headers)

    # ------------------------------------------------------------------ #
    # Peticiones de bajo nivel con reintentos.
    # ------------------------------------------------------------------ #
    def _request(self, url: str, params: dict[str, Any] | None = None) -> Any:
        cfg = self._cfg

        @retry(
            retry=retry_if_exception_type(_RETRYABLE),
            stop=stop_after_attempt(cfg.max_retries),
            wait=wait_exponential_jitter(
                initial=cfg.backoff_base_seconds, max=cfg.backoff_max_seconds
            ),
            reraise=True,
        )
        def _do() -> Any:
            resp = self._session.get(url, params=params, timeout=cfg.timeout_seconds)
            # 429 y 5xx son transitorios -> reintentar; 4xx (salvo 429) son definitivos.
            if resp.status_code == 429 or resp.status_code >= 500:
                raise TransientApiError(
                    f"Respuesta transitoria {resp.status_code} de {url}"
                )
            if resp.status_code >= 400:
                raise SocrataApiError(
                    f"Error definitivo {resp.status_code} de {url}: {resp.text[:300]}"
                )
            try:
                return resp.json()
            except ValueError as exc:  # respuesta no-JSON en 200 -> reintentar
                raise TransientApiError(f"Respuesta no-JSON de {url}: {exc}") from exc

        return _do()

    # ------------------------------------------------------------------ #
    # Operaciones de alto nivel.
    # ------------------------------------------------------------------ #
    def fetch_metadata(self) -> dict[str, Any]:
        """Descarga los metadatos del dataset (incluye la lista de columnas)."""
        logger.info("Descargando metadatos del dataset desde %s", self._cfg.metadata_url)
        meta = self._request(self._cfg.metadata_url)
        if not isinstance(meta, dict) or "columns" not in meta:
            raise SocrataApiError("El endpoint de metadatos no devolvió 'columns'.")
        return meta

    def count_total(self, where: str | None = None) -> int:
        """Devuelve ``count(*)`` del recurso, opcionalmente filtrado por SoQL."""
        params = {"$select": "count(*)"}
        if where:
            params["$where"] = where
        data = self._request(self._cfg.resource_url, params=params)
        try:
            return int(data[0]["count"])
        except (KeyError, IndexError, ValueError, TypeError) as exc:
            raise SocrataApiError(f"Respuesta inesperada de count(*): {data!r}") from exc

    def fetch_page(
        self,
        limit: int,
        order_field: str = ":id",
        after_cursor: str | None = None,
        where: str | None = None,
    ) -> list[dict[str, Any]]:
        """Descarga una página de filas usando paginación por cursor.

        Args:
            limit: número máximo de filas ($limit).
            order_field: campo de ordenamiento estable (por defecto ``:id``).
            after_cursor: valor del cursor de la última fila de la página previa;
                se traduce a ``<order_field> > 'valor'`` para continuar.
            where: filtro SoQL adicional (ej. carga incremental por fecha).

        Returns:
            Lista de filas (dicts). Se incluye ``:id`` en el ``$select`` para
            poder continuar la paginación por cursor.
        """
        clauses: list[str] = []
        if where:
            clauses.append(f"({where})")
        if after_cursor is not None:
            clauses.append(f"{order_field} > '{after_cursor}'")

        # SoQL exige que '*' vaya al inicio del select; :id (columna de sistema)
        # no está incluido en '*', por eso se agrega explícitamente para el cursor.
        select = "*, :id" if order_field == ":id" else "*"
        params: dict[str, Any] = {
            "$select": select,
            "$order": order_field,
            "$limit": limit,
        }
        if clauses:
            params["$where"] = " AND ".join(clauses)

        data = self._request(self._cfg.resource_url, params=params)
        if not isinstance(data, list):
            raise SocrataApiError(f"Se esperaba una lista de filas, se obtuvo: {type(data)}")
        return data

    def close(self) -> None:
        self._session.close()

    def __enter__(self) -> SocrataClient:
        return self

    def __exit__(self, *exc: object) -> None:
        self.close()
