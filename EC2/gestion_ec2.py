import boto3
import os
import time
from dotenv import load_dotenv

# Cargamos variables de entorno
load_dotenv()

# Configuración del cliente
ec2 = boto3.client(
    'ec2',
    aws_access_key_id=os.getenv('AWS_ACCESS_KEY_ID'),
    aws_secret_access_key=os.getenv('AWS_SECRET_ACCESS_KEY'),
    aws_session_token=os.getenv('AWS_SESSION_TOKEN'),
    region_name=os.getenv('AWS_REGION')
)

def administrar_instancia():
    print("--- Creando Instancia EC2 ---")
    
    # Parámetros para crear EC2
    # Obligatorios: ImageId, InstanceType, MaxCount, MinCount
    # Opcionales: KeyName, SecurityGroupIds, TagSpecifications
    
    response = ec2.run_instances(
        ImageId='ami-0440d3b780d96b29d', # AMI de Amazon Linux 2 (Verifica en tu región)
        InstanceType='t2.micro',         # Tipo de instancia (Capa gratuita)
        MinCount=1,                      # Mínimo de instancias a crear
        MaxCount=1,                      # Máximo de instancias a crear
        TagSpecifications=[{
            'ResourceType': 'instance',
            'Tags': [{'Key': 'Name', 'Value': 'ServidorAyudaComunitaria'}]
        }]
    )
    
    instance_id = response['Instances'][0]['InstanceId']
    print(f"Instancia creada con ID: {instance_id}")
    
    # Esperar a que esté corriendo
    print("Esperando a que la instancia esté 'running'...")
    waiter = ec2.get_waiter('instance_running')
    waiter.wait(InstanceIds=[instance_id])

    # 2. PARAR INSTANCIA
    print(f"Parando instancia {instance_id}...")
    ec2.stop_instances(InstanceIds=[instance_id])
    
    # 3. ELIMINAR (TERMINAR) INSTANCIA
    # En un entorno real, esperarías a que se detenga del todo
    print(f"Eliminando (terminando) instancia {instance_id}...")
    # ec2.terminate_instances(InstanceIds=[instance_id]) # Descomentar para borrar

if __name__ == "__main__":
    administrar_instancia()