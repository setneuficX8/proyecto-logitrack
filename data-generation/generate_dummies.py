import os
import pandas as pd
import numpy as np
import random
import yaml
from datetime import datetime, timedelta

directorio_actual = os.path.dirname(__file__)

ruta_config = os.path.join(directorio_actual, "config.yaml")

with open(ruta_config, 'r', encoding='utf-8') as archivo:
    config = yaml.safe_load(archivo)
print(config)

# Semilla de reproducibilidad

SEMILLA = config['semilla']
np.random.seed(SEMILLA)
random.seed(SEMILLA)

# Parametros
vol = config['volumenes']
fecha_inicio = datetime.strptime(config['rango_fechas']['fecha_inicio'], '%Y-%m-%d')
fecha_fin = datetime.strptime(config['rango_fechas']['fecha_fin'], '%Y-%m-%d')
dias_totales = (fecha_fin - fecha_inicio).days

# Diccionarios para los nombres de algunas columnas, con esto se asegura valores mas reales
dic_nombres = config['diccionarios_opciones']['nombres_operadores']
dic_apellidos = config['diccionarios_opciones']['apellidos_operadores']
dic_razon_social = config['diccionarios_opciones']['razones_sociales_clientes']
dic_barrios = config['diccionarios_opciones']['barrios']
dic_ciudades = config['diccionarios_opciones']['ciudades']

def generar_fechas_aleatorias(n, inicio, dias_tot):
    return [inicio + timedelta(days=int(np.random.randint(0, dias_tot))) for _ in range(n)]
# ope_conductores
print("Generando conductores...")
cond_ids = [f'COND_{i+1:04d}' for i in range(vol['ope_conductores'])]
df_ope_conductores = pd.DataFrame({
    "cond_id": cond_ids,
    "nomb_cond": np.random.choice(dic_nombres, vol['ope_conductores']),
    "apell_cond": np.random.choice(dic_apellidos, vol['ope_conductores']),
    "tip_doc": np.random.choice(["CC", "CE", "PEP"], vol['ope_conductores']),
    "num_doc_hash": [f"hash_{np.random.randint(1000000, 9999999)}" for _ in range(vol['ope_conductores'])],
    "fec_ingreso": [f.strftime("%Y-%m-%d") for f in generar_fechas_aleatorias(vol['ope_conductores'], fecha_inicio, dias_totales)],
    "id_ciudad_base": np.random.choice(dic_ciudades, vol['ope_conductores']),
    "tip_vehiculo": np.random.choice(["Moto", "Bicicleta", "Van", "Camion"], vol['ope_conductores'], p=[0.4, 0.2, 0.25, 0.15]),
    "cod_zona_asignada": np.random.randint(1, 100, vol['ope_conductores']),
    "activo": np.random.choice([True, False], vol['ope_conductores'], p=[0.9, 0.1]),
    "calific_promedio_acum": np.round(np.random.uniform(3.0, 5.0, vol['ope_conductores']), 2)
})

# cli_remitentes
print("Generando remitentes...")
remitente_ids = [f"REM_{i:04d}" for i in range(1, vol['cli_remitentes'] + 1)]
df_cli_remitentes = pd.DataFrame({
    "id_remitente": remitente_ids,
    "razon_social": np.random.choice(dic_razon_social, vol['cli_remitentes']),
    "tipo_cliente": np.random.choice(["Ecommerce", "Farmaceutico", "Retail", "Telecomunicaciones", "Otro"], vol['cli_remitentes']),
    "ciudad_principal": np.random.choice(dic_ciudades, vol['cli_remitentes']),
    "sla_entrega_horas": np.random.choice([12, 24, 48, 72], vol['cli_remitentes']),
    "penalidad_porc": np.random.choice([0.02, 0.04, 0.05, 0.08], vol['cli_remitentes']),
    "activo": True
})

# geo_zonas
print("Generando zonas...")
zona_ids = [f"ZONA_{i:04d}" for i in range(1, vol['geo_zonas'] + 1)]
df_geo_zonas = pd.DataFrame({
    "id_zona": zona_ids,
    "nom_zona": [f"Zona Operativa {i}" for i in range(1, vol['geo_zonas'] + 1)],
    "id_ciudad": np.random.choice(dic_ciudades, vol['geo_zonas']),
    "barrio_referencia": np.random.choice(dic_barrios, vol['geo_zonas']),
    "latitud_centroide": np.round(np.random.uniform(4.0, 11.0, vol['geo_zonas']), 6),
    "longitud_centroide": np.round(np.random.uniform(-75.0, -73.0, vol['geo_zonas']), 6),
    "nivel_trafico_prom": np.random.choice(["Bajo", "Medio", "Alto", "Critico"], vol['geo_zonas']),
    "tip_zona": np.random.choice(["Urbana", "Rural", "Dificil Acceso"], vol['geo_zonas'], p=[0.7, 0.2, 0.1]),
    "distancia_bodega_km": np.round(np.random.uniform(1.5, 50.0, vol['geo_zonas']), 2)
})

# tms_envios
print("Generando envíos, esto puede tardar un poco...") # la cantidad de registros es muy numerosa
envio_ids = [f"ENV_{i:08d}" for i in range(1, vol['tms_envios'] + 1)]
fechas_recepcion_dt = generar_fechas_aleatorias(vol['tms_envios'], fecha_inicio, dias_totales)

# Simulación de la tasa de fallos
estados = np.random.choice(["Entregado", "Fallido"], vol['tms_envios'], p=[0.857, 0.143])
causas = ["Destinatario ausente", "Direccion incorrecta", "Zona dificil acceso", "Paquete rechazado", "Otro"]
probs_causas = [0.41, 0.27, 0.18, 0.09, 0.05]

motivos_fallo = [np.random.choice(causas, p=probs_causas) if est == "Fallido" else "Ninguno" for est in estados]
fechas_entrega_dt = [f + timedelta(days=int(np.random.choice([0, 1, 2]))) if est == "Entregado" else pd.NaT for f, est in zip(fechas_recepcion_dt, estados)]

df_tms_envios = pd.DataFrame({
    "id_envio": envio_ids,
    "id_remitente": np.random.choice(remitente_ids, vol['tms_envios']),
    "cond_id": np.random.choice(cond_ids, vol['tms_envios']),
    "id_zona_destino": np.random.choice(zona_ids, vol['tms_envios']),
    "tip_paquete": np.random.choice(["Documento", "Paquete Pequeño", "Caja Mediana", "Carga Pesada"], vol['tms_envios']),
    "peso_kg": np.round(np.random.uniform(0.1, 45.0, vol['tms_envios']), 2),
    "fec_recepcion": [f.strftime("%Y-%m-%d") for f in fechas_recepcion_dt],
    "hra_recepcion": [f.strftime("%H:%M:%S") for f in fechas_recepcion_dt],
    "fec_entrega_programada": [(f + timedelta(days=1)).strftime("%Y-%m-%d") for f in fechas_recepcion_dt],
    "fec_intento1": [f.strftime("%Y-%m-%d") for f in fechas_recepcion_dt],
    "hra_intento1": [(f + timedelta(hours=4)).strftime("%H:%M:%S") for f in fechas_recepcion_dt],
    "resultado_intento1": estados,
    "fec_intento2": [None] * vol['tms_envios'],
    "hra_intento2": [None] * vol['tms_envios'],
    "resultado_intento2": ["N/A"] * vol['tms_envios'],
    "fec_entrega_real": [f.strftime("%Y-%m-%d %H:%M:%S") if pd.notnull(f) else None for f in fechas_entrega_dt],
    "estado_final": estados,
    "motivo_fallo_cod": motivos_fallo,
    "vr_declarado": np.round(np.random.uniform(15000, 3000000, vol['tms_envios']), 2)
})

# gps_rutas
print("Generando rutas...")
df_gps_rutas = pd.DataFrame({
    "id_ruta": [f"RUT_{i:07d}" for i in range(1, vol['gps_rutas'] + 1)],
    "cond_id": np.random.choice(cond_ids, vol['gps_rutas']),
    "fec_ruta": [f.strftime("%Y-%m-%d") for f in generar_fechas_aleatorias(vol['gps_rutas'], fecha_inicio, dias_totales)],
    "hra_inicio": "06:00:00",
    "hra_fin": "16:00:00",
    "km_recorridos": np.round(np.random.uniform(10.0, 150.0, vol['gps_rutas']), 2),
    "num_paradas_plan": np.random.randint(20, 60, vol['gps_rutas']),
    "num_paradas_real": np.random.randint(15, 65, vol['gps_rutas']),
    "desviacion_ruta_km": np.round(np.random.uniform(0.0, 15.0, vol['gps_rutas']), 2),
    "consumo_combustible": np.round(np.random.uniform(2.0, 15.0, vol['gps_rutas']), 2)
})

# cal_destinatarios
print("Generando calificaciones de destinatarios...")
df_cal_destinatarios = pd.DataFrame({
    "id_calificacion": [f"CAL_{i:07d}" for i in range(1, vol['cal_destinatarios'] + 1)],
    "id_envio": np.random.choice(envio_ids, vol['cal_destinatarios']),
    "fec_calificacion": [f.strftime("%Y-%m-%d") for f in generar_fechas_aleatorias(vol['cal_destinatarios'], fecha_inicio, dias_totales)],
    "puntaje_1_5": np.random.randint(1, 6, vol['cal_destinatarios']),
    "comentario_texto": np.random.choice(["Excelente", "Buen servicio", "Tardó mucho", "Paquete dañado", "Amable"], vol['cal_destinatarios']),
    "canal_calificacion": np.random.choice(["App", "Web", "SMS", "Email"], vol['cal_destinatarios'])
})

# dir_novedades
print("Generando novedades...")
df_dir_novedades = pd.DataFrame({
    "id_novedad": [f"NOV_{i:07d}" for i in range(1, vol['dir_novedades'] + 1)],
    "id_envio": np.random.choice(envio_ids, vol['dir_novedades']),
    "fec_novedad": [f.strftime("%Y-%m-%d") for f in generar_fechas_aleatorias(vol['dir_novedades'], fecha_inicio, dias_totales)],
    "tip_novedad": np.random.choice(["Accidente", "Robo", "Clima extremo", "Falla mecánica", "Cierre vial"], vol['dir_novedades']),
    "desc_novedad": ["Novedad reportada en ruta"] * vol['dir_novedades'],
    "id_agente_registro": [f"AGE_{np.random.randint(10,99)}" for _ in range(vol['dir_novedades'])],
    "requiere_accion": np.random.choice([True, False], vol['dir_novedades'])
})

# En esta parte ya sería la inyección de registros nulos y anomalías para la calidad de datos
print("Aplicando nulos y anomalías...")

# Nulos en TMS_ENVIOS (5%)
idx_nulls = df_tms_envios.sample(frac=0.05).index
df_tms_envios.loc[idx_nulls, 'tip_paquete'] = np.nan

# Inyección de fechas inconsistentes (entrega antes de recepción)
idx_anomalia_1 = df_tms_envios.sample(n=150).index
df_tms_envios.loc[idx_anomalia_1, 'fec_entrega_real'] = (fecha_inicio - timedelta(days=365)).strftime("%Y-%m-%d %H:%M:%S")

# Inyección de valores negativos en vr_declarado
idx_anomalia_2 = df_tms_envios.sample(n=100).index
df_tms_envios.loc[idx_anomalia_2, 'vr_declarado'] = -9999.99

# Inyección de valores duplicados exactos en TMS_ENVIOS
df_duplicados = df_tms_envios.sample(n=50)
df_tms_envios = pd.concat([df_tms_envios, df_duplicados], ignore_index=True)

# Esta parte corresponde a la exportación de los datos generados arriba
rutas_raw = config.get('rutas_salida', {'csv': './datos_salida/csv', 'parquet': './datos_salida/parquet'})
rutas = {
    k: os.path.join(directorio_actual, v) for k, v in rutas_raw.items()
}
os.makedirs(rutas.get('csv', os.path.join(directorio_actual, 'datos_salida', 'csv')), exist_ok=True)
os.makedirs(rutas.get('parquet', os.path.join(directorio_actual, 'datos_salida', 'parquet')), exist_ok=True)

tablas = {
    "ope_conductores": df_ope_conductores,
    "cli_remitentes": df_cli_remitentes,
    "geo_zonas": df_geo_zonas,
    "tms_envios": df_tms_envios,
    "gps_rutas": df_gps_rutas,
    "cal_destinatarios": df_cal_destinatarios,
    "dir_novedades": df_dir_novedades
}

print("Exportando archivos...")
for nombre, df in tablas.items():
    if 'csv' in config.get('formato_salida', ['csv', 'parquet']):
        df.to_csv(os.path.join(rutas.get('csv', os.path.join(directorio_actual, 'datos_salida', 'csv')), f"{nombre}.csv"), index=False)
    if 'parquet' in config.get('formato_salida', ['csv', 'parquet']):
        df.to_parquet(os.path.join(rutas.get('parquet', os.path.join(directorio_actual, 'datos_salida', 'parquet')), f"{nombre}.parquet"), index=False)
    print(f"-> {nombre} guardada exitosamente.")

print("Exportación finalizada exitosamente.")