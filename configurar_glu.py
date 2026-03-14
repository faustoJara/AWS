import boto3
import os
from dotenv import load_dotenv

load_dotenv()

glue = boto3.client('glue', aws_access_key_id=os.getenv("ACCESS_KEY"), aws_secret_access_key=os.getenv("SECRET_KEY"), aws_session_token=os.getenv("SESSION_TOKEN"), region_name=os.getenv("REGION"))

db_name = 'catalogo_empresa'
rol_glue = 'LabRole'

# Crear Base de datos en el catálogo
try:
    glue.create_database(DatabaseInput={'Name': db_name})
    print(f"Base de datos {db_name} creada en el catálogo de Glue.")
except Exception:
    print("La base de datos ya existe.")

# Crear Crawler S3
try:
    glue.create_crawler(
        Name='crawler_empleados_s3',
        Role=rol_glue,
        DatabaseName=db_name,
        Targets={'S3Targets': [{'Path': f's3://{os.getenv("S3_BUCKET")}/entrada/'}]}
    )
    glue.start_crawler(Name='crawler_empleados_s3')
    print("Crawler de S3 creado y ejecutándose.")
except Exception as e:
    print(f"Error creando crawler: {e}")