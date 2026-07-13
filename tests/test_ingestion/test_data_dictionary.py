"""Pruebas de la generación del diccionario de datos."""

from __future__ import annotations

from ingestion.data_dictionary import generate_data_dictionary
from ingestion.schema_validation import validate_schema


def test_generate_dictionary_writes_markdown(real_metadata, expected_schema, tmp_path):
    report = validate_schema(real_metadata, expected_schema)
    out = tmp_path / "diccionario_datos.md"
    path = generate_data_dictionary(
        real_metadata, expected_schema, out, total_rows=8815647, report=report
    )
    assert path.is_file()
    content = path.read_text(encoding="utf-8")

    # Cabecera y conteo total.
    assert "Diccionario de Datos" in content
    assert "8,815,647" in content
    # Todas las columnas reales aparecen.
    assert "id_del_proceso" in content
    assert "conteo_de_respuestas_a_ofertas" in content
    # Documenta las discrepancias contra el PRD (regla de oro).
    assert "Departamento y Municipio de Ejecución" in content
    assert "proveedores_unicos_con" in content
