import boto3
import os
import time
from dotenv import load_dotenv

load_dotenv()

# Parámetros de conexión
session_params = {
    'aws_access_key_id': os.getenv('AWS_ACCESS_KEY_ID'),
    'aws_secret_access_key': os.getenv('AWS_SECRET_ACCESS_KEY'),
    'aws_session_token': os.getenv('AWS_SESSION_TOKEN'),
    'region_name': os.getenv('AWS_REGION')
}

ec2 = boto3.client('ec2', **session_params)
efs = boto3.client('efs', **session_params)
ssm = boto3.client('ssm', **session_params) # Usaremos SSM para escribir el archivo

def ejecutar_efs_con_archivo_automatico(instance_id):
    # 1. Crear el Sistema de Archivos
    print("1. Creando EFS...")
    fs = efs.create_file_system(PerformanceMode='generalPurpose', Encrypted=True)
    fs_id = fs['FileSystemId']
    
    # Esperar a que el EFS esté listo (AWS tarda unos segundos)
    time.sleep(15)

    # 2. Crear el Mount Target (El "enchufe" en la red)
    instancia = ec2.describe_instances(InstanceIds=[instance_id])
    subnet_id = instancia['Reservations'][0]['Instances'][0]['SubnetId']
    
    print(f"2. Creando punto de acceso en subred {subnet_id}...")
    efs.create_mount_target(FileSystemId=fs_id, SubnetId=subnet_id)
    
    # Esperar a que el punto de acceso se active
    print("Esperando propagación de red (30 seg)...")
    time.sleep(30)

    # 3. AÑADIR ARCHIVO DE FORMA AUTOMÁTICA
    # Preparamos el comando de Linux que enviamos a la EC2
    nombre_archivo = "manual_ong_voluntarios.txt"
    contenido = "Bienvenido a la plataforma de ayuda. Este archivo vive en el EFS compartido."
    
    comando = [
        "sudo yum install -y amazon-efs-utils", # Instala herramientas de EFS
        "sudo mkdir -p /mnt/efs",               # Crea la carpeta de montaje
        f"sudo mount -t efs {fs_id}:/ /mnt/efs", # Monta el disco
        f"echo '{contenido}' | sudo tee /mnt/efs/{nombre_archivo}" # Crea el archivo
    ]

    print(f"3. Enviando comando a EC2 para crear {nombre_archivo}...")
    
    try:
        ssm.send_command(
            InstanceIds=[instance_id],
            DocumentName="AWS-RunShellScript",
            Parameters={'commands': comando}
        )
        print("¡Comando enviado con éxito! El archivo se está creando en el EFS.")
    except Exception as e:
        print(f"Nota: Para ejecutar comandos automáticos, la instancia necesita un rol de IAM para SSM. Error: {e}")
        print(f"Si falla, puedes hacerlo manual: mount -t efs {fs_id}:/ /mnt/efs")

if __name__ == "__main__":
    MI_ID_INSTANCIA = "i-0ccf3f1d79b5fa084" 
    ejecutar_efs_con_archivo_automatico(MI_ID_INSTANCIA)