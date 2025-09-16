from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

# 1.

# 1.1 Debes de crear la base de datos

# ⚠️ Cambia los datos según tu MySQL
MYSQL_USER = "root"
MYSQL_PASSWORD = "123123"
MYSQL_HOST = "localhost"
MYSQL_DB = "testdb"


# Se construye la URL de conexión con la base de datos.
# - mysql+pymysql → indica el motor de base de datos y el driver usado.
# - {MYSQL_USER}:{MYSQL_PASSWORD} → credenciales de acceso.
# - @{MYSQL_HOST}/{MYSQL_DB} → servidor y base de datos a la que se conectará.
DATABASE_URL = f"mysql+pymysql://{MYSQL_USER}:{MYSQL_PASSWORD}@{MYSQL_HOST}/{MYSQL_DB}"


# Se crea el "engine" de SQLAlchemy, que es el objeto que maneja la conexión con la base de datos.
# Usará la URL definida en DATABASE_URL.
engine = create_engine(DATABASE_URL)

# Se crea una fábrica de sesiones de base de datos.
# - autocommit=False → las transacciones no se confirman automáticamente.
# - autoflush=False → evita que los cambios se sincronicen automáticamente con la base de datos.
# - bind=engine → vincula la sesión al motor de base de datos creado antes.
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Se crea la clase base para declarar los modelos de la base de datos (tablas).
# Todas las clases que representen tablas deben heredar de esta "Base".
Base = declarative_base()

# Dependencia para obtener sesión en FastAPI
def get_db():
    # Se define una función que devuelve una sesión de base de datos.
    # Se crea una nueva sesión (conexión).
    db = SessionLocal()
    try:
        # Se entrega la sesión al código que la requiera (con 'yield').
        yield db
    finally:
        # Al terminar, se asegura que la sesión se cierre (libera recursos).
        db.close()













