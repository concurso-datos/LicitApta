"""Módulo de ingesta de LicitApta.

Descarga por lotes del dataset SECOP II (p6dx-8zbt) desde la API SODA2,
validación de esquema (fail-fast), generación del diccionario de datos y
almacenamiento en la Raw Layer (Parquet). Ver PRD secciones 7, 8, 9.3, 11.
"""
