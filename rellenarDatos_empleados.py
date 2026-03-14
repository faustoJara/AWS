import pandas as pd
from faker import Faker
import random
import boto3
import mysql.connector
from pymongo import MongoClient
import os
from dotenv import load_dotenv
import certifi

load_dotenv()
fake = Faker('es_ES')

def rellenar_todos_los_sistemas(endpoint):
    # 1. Configurar conexiones
    config_rds = {"user": os.getenv("DB_USER"), "password": os.getenv("DB_PASSWORD"), "host": endpoint, "database": os.getenv("DB_NAME")}
    cnx = mysql.connector.connect(**config_rds)
    cursor = cnx.cursor()
    
    mongo_client = MongoClient(os.getenv("MONGO_URI"))
    db_mongo = mongo_client[os.getenv("DB_NAME")]
    coleccion_mongo = db_mongo["evaluaciones"]
    
    s3_client = boto3.client('s3', aws_access_key_id=os.getenv("ACCESS_KEY"), aws_secret_access_key=os.getenv("SECRET_KEY"), aws_session_token=os.getenv("SESSION_TOKEN"), region_name=os.getenv("REGION"))
    bucket_name = os.getenv("S3_BUCKET")

    # Crear bucket si no existe
    try:
        s3_client.create_bucket(Bucket=bucket_name)
    except Exception:
        pass

    datos_s3 = []
    
    # 2. Generar datos e insertar
    print("Generando e insertando datos...")
    for _ in range(50):
        email = fake.unique.company_email()
        
        # Datos S3 (Guardamos en lista para el CSV)
        datos_s3.append({
            "nombre": fake.name(),
            "email": email,
            "departamento": random.choice(["IT", "RRHH", "Finanzas", "Marketing"]),
            "puesto": random.choice(["Junior", "Mid", "Senior", "Lead"]),
            "sueldo": round(random.uniform(25000, 80000), 2),
            "antigüedad": random.randint(1, 15)
        })
        
        # Insertar en RDS
        cursor.execute(
            "INSERT INTO actividad (email, proyecto, horas_trabajadas, rol) VALUES (%s, %s, %s, %s)",
            (email, fake.bs(), random.randint(50, 200), random.choice(["Desarrollador", "Analista", "Manager"]))
        )
        
        # Insertar en Mongo
        coleccion_mongo.insert_one({
            "email": email,
            "rendimiento": round(random.uniform(1.0, 5.0), 1),
            "feedback_ultimo_mes": fake.sentence(),
            "fecha_ultima_evaluacion": fake.date_this_year().isoformat()
        })

    # Guardar CSV y subir a S3
    df_s3 = pd.DataFrame(datos_s3)
    # Introducimos un duplicado y un nulo a propósito para la limpieza (Paso 7)
    df_s3 = pd.concat([df_s3, df_s3.iloc[[0]]])
    df_s3.loc[5, 'sueldo'] = None
    
    df_s3.to_csv('empleados_s3.csv', index=False)
    s3_client.upload_file('empleados_s3.csv', bucket_name, 'entrada/empleados.csv')
    
    cnx.commit()
    cursor.close()
    cnx.close()
    print("¡Datos generados y cargados en S3, RDS y Mongo!")

# NOTA: Ejecuta tu script principal (scriptRDS.py) llamando a esta función tras crear la BD.