import mysql.connector
from dotenv import load_dotenv
import os

load_dotenv()

def create_bd(endpoint):
    config = {
        "user": os.getenv("DB_USER"),
        "password": os.getenv("DB_PASSWORD"),
        "host": endpoint
    }
    
    DB_NAME = os.getenv("DB_NAME")
    
    # Tabla para RDS según la rúbrica
    tabla_actividad = (
        "CREATE TABLE IF NOT EXISTS actividad ("
        " email VARCHAR(100) PRIMARY KEY,"
        " proyecto VARCHAR(100),"
        " horas_trabajadas INT,"
        " rol VARCHAR(50))"
    )

    cnx = mysql.connector.connect(**config)
    cursor = cnx.cursor()

    cursor.execute(f"CREATE DATABASE IF NOT EXISTS {DB_NAME}")
    cursor.execute(f"USE {DB_NAME}")
    
    print("Creando tabla actividad...")
    cursor.execute(tabla_actividad)
    
    print("Base de datos y tabla creadas correctamente.")
    cursor.close()
    cnx.close()