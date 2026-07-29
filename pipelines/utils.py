"""
# MÓDULO DE FUNCIONES AUXILIARES (UTILS)
# Este es un módulo con funciones reutilizables para el pipeline de datos en Microsoft Fabric / PySpark.
"""

import uuid
from datetime import datetime
from pyspark.sql import SparkSession
from pyspark.sql import functions as F

def get_spark_session(app_name: str = "LogiTrack_Pipeline") -> SparkSession:
    """Obtiene o crea una sesión activa de PySpark."""
    try:
        return spark # Utiliza la sesión activa de Fabric si existe
    except NameError:
        return SparkSession.builder.appName(app_name).getOrCreate()

def hash_sha256(col_name: str):
    """Retorna una expresión de PySpark para enmascarar PII mediante SHA-256."""
    return F.sha2(F.col(col_name).cast("string"), 256)

def generate_batch_id() -> str:
    """Genera un UUID único para trazabilidad y auditoría de la corrida."""
    return str(uuid.uuid4())