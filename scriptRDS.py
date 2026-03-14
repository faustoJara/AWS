from crearRDS import create_rds_instance
from crearBD_empleados import create_bd
from rellenarDatos_empleados import rellenar_todos_los_sistemas

print("=== Iniciando proceso de despliegue y carga de datos ===")

# 1. Crear la instancia RDS y obtener el endpoint (Usa el crearRDS.py que ya tenías)
print("\n[Paso 1]: Creando/Verificando instancia RDS...")
endpoint = create_rds_instance()
print(f"-> Endpoint obtenido: {endpoint}")

# 2. Crear la base de datos y la tabla 'actividad' en MariaDB
print("\n[Paso 2]: Creando Base de Datos y tabla de actividad...")
create_bd(endpoint)

# 3. Rellenar S3, RDS y MongoDB Atlas con datos sintéticos de empleados
print("\n[Paso 3]: Generando datos sintéticos y enviándolos a S3, RDS y Mongo...")
rellenar_todos_los_sistemas(endpoint)

print("\n=== Proceso de infraestructura y carga inicial FINALIZADO con éxito ===")