import boto3
import time
import os
from dotenv import load_dotenv

load_dotenv()

athena = boto3.client('athena', 
    aws_access_key_id=os.getenv("ACCESS_KEY"), 
    aws_secret_access_key=os.getenv("SECRET_KEY"), 
    aws_session_token=os.getenv("SESSION_TOKEN"), 
    region_name=os.getenv("REGION")
)

BUCKET_SALIDA = "repositorio-empleados-analitica-2026"
DATABASE = "catalogo_empresa"
RESULTADOS_ATHENA = f"s3://{BUCKET_SALIDA}/athena_results/"

def ejecutar_query_athena(query):
    print(f"Ejecutando: {query[:50]}...")
    response = athena.start_query_execution(
        QueryString=query,
        QueryExecutionContext={'Database': DATABASE},
        ResultConfiguration={'OutputLocation': RESULTADOS_ATHENA}
    )
    
    query_id = response['QueryExecutionId']
    
    # Esperar a que la consulta termine
    while True:
        status = athena.get_query_execution(QueryExecutionId=query_id)['QueryExecution']['Status']['State']
        if status in ['SUCCEEDED', 'FAILED', 'CANCELLED']:
            break
        time.sleep(2)
        
    if status == 'SUCCEEDED':
        resultados = athena.get_query_results(QueryExecutionId=query_id)
        for fila in resultados['ResultSet']['Rows']:
            print([dato.get('VarCharValue', 'N/A') for dato in fila['Data']])
    else:
        print(f"Error en la consulta: {status}")

# 1. Crear la tabla en Athena leyendo los Parquet generados por tu Job ETL
query_crear_tabla = f"""
CREATE EXTERNAL TABLE IF NOT EXISTS empleados_final (
  `email` string,
  `nombre` string,
  `puesto` string,
  `sueldo` double,
  `antigüedad` int,
  `proyecto` string,
  `horas_trabajadas` int,
  `rol` string,
  `rendimiento` double,
  `feedback_ultimo_mes` string,
  `fecha_ultima_evaluacion` string,
  `categoria_sueldo` string
)
PARTITIONED BY (departamento string)
STORED AS PARQUET
LOCATION 's3://{BUCKET_SALIDA}/salida_athena/'
TBLPROPERTIES ('classification'='parquet');
"""

# 2. Cargar las particiones
query_cargar_particiones = "MSCK REPAIR TABLE empleados_final;"

# 3. Consulta Analítica: Promedio de horas y rendimiento por departamento
query_analisis = """
SELECT departamento, 
       ROUND(AVG(sueldo), 2) as sueldo_medio, 
       ROUND(AVG(horas_trabajadas), 2) as horas_medias, 
       ROUND(AVG(rendimiento), 2) as rendimiento_medio
FROM empleados_final
GROUP BY departamento;
"""

if __name__ == "__main__":
    print("--- Creando tabla final en Athena ---")
    ejecutar_query_athena(query_crear_tabla)
    
    print("\n--- Cargando particiones de S3 ---")
    ejecutar_query_athena(query_cargar_particiones)
    
    print("\n--- Ejecutando Análisis de Empleados ---")
    ejecutar_query_athena(query_analisis)