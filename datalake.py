import pandas as pd
import mysql.connector
from pymongo import MongoClient
import boto3
import os
import certifi
from dotenv import load_dotenv

load_dotenv()

# Conexión a S3
s3 = boto3.client('s3', 
    aws_access_key_id=os.getenv("ACCESS_KEY"), 
    aws_secret_access_key=os.getenv("SECRET_KEY"), 
    aws_session_token=os.getenv("SESSION_TOKEN"), 
    region_name=os.getenv("REGION")
)
bucket_name = os.getenv("S3_BUCKET")

print("1. Extrayendo datos de RDS...")
# IMPORTANTE: Escribe tu endpoint real de RDS aquí abajo
endpoint = "database-empleados.cbcv6x0yr41k.us-east-1.rds.amazonaws.com" 

cnx = mysql.connector.connect(
    user=os.getenv("DB_USER"), password=os.getenv("DB_PASSWORD"),
    host=endpoint, database=os.getenv("DB_NAME")
)
df_rds = pd.read_sql("SELECT * FROM actividad", cnx)
df_rds.to_csv("actividad_rds.csv", index=False)
cnx.close()

print("2. Extrayendo datos de MongoDB Atlas...")
mongo_client = MongoClient(os.getenv("MONGO_URI"), tlsCAFile=certifi.where())
db_mongo = mongo_client[os.getenv("DB_NAME")]
datos_mongo = list(db_mongo["evaluaciones"].find({}, {"_id": 0}))
df_mongo = pd.DataFrame(datos_mongo)
df_mongo.to_csv("evaluaciones_mongo.csv", index=False)

print("3. Subiendo fuentes al Data Lake (S3)...")
s3.upload_file("actividad_rds.csv", bucket_name, "rds_datos/actividad.csv")
s3.upload_file("evaluaciones_mongo.csv", bucket_name, "mongo_datos/evaluaciones.csv")
print("¡Integración completada! Los datos están listos para AWS Glue.")