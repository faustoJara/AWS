import boto3
import os
import time
from dotenv import load_dotenv

load_dotenv()

# Configuración del cliente
ec2 = boto3.client(
    'ec2',
    aws_access_key_id=os.getenv('AWS_ACCESS_KEY_ID'),
    aws_secret_access_key=os.getenv('AWS_SECRET_ACCESS_KEY'),
    aws_session_token=os.getenv('AWS_SESSION_TOKEN'),
    region_name=os.getenv('AWS_REGION')
)

def gestionar_ebs(instance_id):
    # 1. Averiguar en qué zona exacta está tu instancia
    instancia_info = ec2.describe_instances(InstanceIds=[instance_id])
    zona_actual = instancia_info['Reservations'][0]['Instances'][0]['Placement']['AvailabilityZone']
    
    print(f"Tu instancia está en la zona: {zona_actual}")
    # 1. CREAR EL VOLUMEN EBS
    # Obligatorios: AvailabilityZone (debe ser la misma que la de tu EC2), Size (en GiB)
    # Opcionales: VolumeType (gp3 es el más moderno y barato), Tags
    
    # Nota: Usamos 'us-east-1a'. Asegúrate de que tu EC2 esté en esa misma zona.
    
    
    respuesta_vol = ec2.create_volume(
        AvailabilityZone=zona_actual, 
        Size=1, # 1 GB es suficiente para pruebas
        VolumeType='gp3',
        TagSpecifications=[{
            'ResourceType': 'volume',
            'Tags': [{'Key': 'Name', 'Value': 'DiscoDatosDonaciones'}]
        }]
    )
    
    volume_id = respuesta_vol['VolumeId']
    print(f"Volumen creado con ID: {volume_id}. Esperando a que esté disponible...")
    
    # Esperar a que el volumen esté listo para ser usado
    waiter = ec2.get_waiter('volume_available')
    waiter.wait(VolumeIds=[volume_id])

    # 2. ASOCIAR EL VOLUMEN A LA EC2
    # Obligatorios: Device, InstanceId, VolumeId
    # El 'Device' es la ruta donde Linux "verá" el disco físicamente.
    print(f"Asociando volumen {volume_id} a la instancia {instance_id}...")
    ec2.attach_volume(
        Device='/dev/sdh',
        InstanceId=instance_id,
        VolumeId=volume_id
    )

    # 3. EXPLICACIÓN SOBRE AÑADIR UN ARCHIVO
    print("\n--- PASO FINAL: Añadir un archivo ---")
    print("> NOTA TEÓRICA:")
    print("Para añadir un archivo físicamente al EBS desde Python, deberías conectar por SSH")
    print("o usar 'SSM Run Command'. El flujo sería:")
    print("1. Formatear el disco: `sudo mkfs -t xfs /dev/sdh` ")
    print("2. Montarlo: `sudo mount /dev/sdh /mnt` ")
    print("3. Crear archivo: `echo 'Donación 1: Alimentos' > /mnt/registro.txt` ")

if __name__ == "__main__":
    # AQUÍ DEBES PONER EL ID QUE TE DIO EL SCRIPT ANTERIOR
    MI_INSTANCIA = "i-0ccf3f1d79b5fa084" 
    gestionar_ebs(MI_INSTANCIA)