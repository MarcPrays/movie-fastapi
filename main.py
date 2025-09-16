# 1.
# LLAMAMOS A LA CLASE "FastAPI"
from fastapi import FastAPI, Body, Path, Query, Request, HTTPException, Depends
from pydantic import BaseModel, Field
from fastapi.security import HTTPBearer


from userjwt import create_token, verificate_token


from bd.database import Base, engine, get_db

from routers.movie import routerMovie
import os
import uvicorn


# Creamos una instancia de la aplicación FastAPI y le pasamos parámetros opcionales de configuración:
app = FastAPI(
    # Título de la API que aparecerá en la documentación automática (Swagger y ReDoc)
    title='Primeros pasos FastAPI',
    # Descripción de la API, útil para explicar el propósito del proyecto en la documentación
    description='Esta pagina es para documentar la API',
    # Versión de la API, ayuda a llevar control de cambios y actualizaciones
    version='0.0.1'
)

app.include_router(routerMovie)



# Definimos una ruta en FastAPI con el método GET, que responderá cuando el cliente acceda a la raíz "/" de la API, "tags" sirve para poner una etiqueta en la documentacion de la API
@app.get("/", tags=["Raiz"]) # --> http://127.0.0.1:8000
# Declaramos una función asincrónica llamada leer_raiz que se ejecutará cuando se acceda a la ruta "/"
async def leer_raiz():
    # La función devuelve un diccionario de Python, que FastAPI convierte automáticamente en un objeto JSON como respuesta
    return {"Saludo": "Hola"}


# --------------------- 2. HTTP -----------------------------

"""
¿Qué es HTTP?

HTTP significa HyperText Transfer Protocol (Protocolo de Transferencia de Hipertexto).

Es un protocolo de comunicación que usan los navegadores, aplicaciones y servidores para enviar y recibir información en la web.

Por ejemplo:

Cuando entras a https://google.com, tu navegador hace una petición HTTP al servidor de Google.

El servidor responde con otra respuesta HTTP que contiene la página web.

HTTP define métodos o "verbos" para interactuar con la información, como:

 -- GET → obtener datos (ejemplo: leer usuarios).

 -- POST → enviar datos (ejemplo: registrar un usuario).

 -- PUT → actualizar datos.

 -- DELETE → borrar datos.
"""

# Metodo GET para peliculas

movies = [
    {
        "id": 1,
        "title": "El padrino",
        "overview": "El Padrino es una pelicula de 1972 dirigida por Francis Coppola",
        "year": "1972",
        "rating": 9.2,
        "category": "Crimen"
    },
    {
        "id": 2,
        "title": "Vengadores",
        "overview": "Heroes que salvan el mundo",
        "year": "2012",
        "rating": 9.5,
        "category": "Accion"
    },
    {
        "id": 3,
        "title": "Duro de matar",
        "overview": "Hombre que no muere",
        "year": "2015",
        "rating": 9.0,
        "category": "Accion"
    }

]


# Se define una clase llamada BearerJWT que hereda de HTTPBearer.
# HTTPBearer es un sistema de seguridad de FastAPI para autenticar
# usando tokens Bearer (ejemplo: Authorization: Bearer <token>).
class BearerJWT(HTTPBearer):
    # Se sobrescribe el método especial __call__, que hace que la clase
    # se pueda "llamar" como si fuera una función.
    # Este método recibe el objeto 'request' (la petición HTTP que llega al servidor).
    # 'async' indica que esta función es asíncrona.
    async def __call__(self, request: Request):
        # Se llama al método __call__ original de la clase padre (HTTPBearer).
        # Esto valida que en la cabecera de la petición venga algo como:
        # Authorization: Bearer <token>
        # El resultado se guarda en 'auth', que contiene los datos de autenticación.
        auth = await super().__call__(request)
        # Aquí se toma el token que estaba en 'auth' (auth.token),
        # Esa función se encarga de decodificar/verificar el token JWT
        # y devolver la información que contiene (por ejemplo, email, id, etc.).
        data = verificate_token(auth.credentials)
        if(data["email"] != "marcos@gmail.com"):
            raise HTTPException(status_code=403, detail="Credencial incorrecta")


@app.get("/movies", tags=["Peliculas"], dependencies=[Depends(BearerJWT())])
async def get_movies():
    return movies


# PARAMETROS DE RUTA {}
# SE USA EL PARAMETRO PATH CUANDO DEBE SER OBLIGATORIO INGRESARLO
@app.get("/movies/{id}", tags=["Peliculas"])
# id: int = Path(ge=1, le=10) significa lo siguiente:
#   - "id" debe ser un número entero (int)
#   - ge=1 → el valor mínimo permitido es 1 (greater or equal → mayor o igual a 1)
#   - le=10 → el valor máximo permitido es 10 (less or equal → menor o igual a 10)
async def get_movie(id: int = Path(ge=1, le=10)):
    # Recorremos la lista de películas (movies) elemento por elemento
    for item in movies:
        # Si el id del elemento actual coincide con el id recibido en la ruta
        if(item["id"] == id):
            # Retornamos esa película como respuesta en formato JSON
            return item
    # Si no se encuentra ninguna película con ese id, retornamos una lista vacía
    return []


# PARAMETROS DE QUERY 
"""
En FastAPI, un Query Parameter (parámetro de consulta) es un valor que se pasa en la URL, después del signo de interrogación ?.

Ejemplo de URL con query parameters:

http://127.0.0.1:8000/items/?skip=10&limit=5

Aquí tenemos dos parámetros de consulta:

skip=10

limit=5
"""

@app.get("/movies/", tags=["Peliculas"])
# En la funcion "Query()" estamos definiendo que como minimo tenga 3 caracteres y maximo 20 entre ese rango
async def obtener_category_pelicula(category: str = Query(min_length=3, max_length=20)):
    peliculas_filtradas = []
    for item in movies:
        if(item["category"] == category):
            peliculas_filtradas.append(item)
    return peliculas_filtradas


# METODO POST

# 1ra forma de crear una pelicula
@app.post("/movies", tags=["Peliculas"])
async def crear_pelicula(
    id: int = Body(),
    title: str = Body(),
    overview: str = Body(),
    year: int = Body(),
    rating: float = Body(),
    category: str = Body()
):
    movies.append(
    {
        "id": id,
        "title": title,
        "overview": overview,
        "year": year,
        "rating": rating,
        "category": category 
    }
    )

# 2da forma de crear la pelicula
"""
BaseModel no es de Python puro, sino que viene de la librería Pydantic (que FastAPI usa por debajo).
Sirve para crear modelos de datos con validación automática.

Cuando una clase hereda de BaseModel:

Define la estructura de los datos (qué campos existen y de qué tipo son).

Valida automáticamente los tipos de datos.

Convierte los datos en JSON de forma sencilla.
"""
class Movies(BaseModel):
    id: int 
    # Esto permite poner por defecto una descripcion
    title: str = Field(default="Titulo de la Pelicula", min_length=4, max_length=20) 
    overview: str = Field(default="Descripcion")
    year: int = Field(default=0)
    rating: float = Field(ge=1, le=10)
    category: str = Field(default="Categoria")

@app.post("/movies2", tags=["Peliculas"])
async def crear_pelicula(movie: Movies):
    movies.append(movie)
    return "Pelicula agregada"


# METODO PUT
@app.put("/movies/{id}", tags=["Peliculas"])
async def modificar_pelicula(id: int, movie: Movies):
    for index, item in enumerate(movies):
        if(item["id"] == id or item["id"] == movie.id):
            movies[index] = movie
            return "Pelicula modificada"
    

# METODO DELETE
@app.delete("/movies/{id}", tags=["Peliculas"])
async def eliminar_pelicula(id: int):
    for item in movies:
        if(item["id"] == id):
            movies.remove(item)


# 3. -------------------- JSON WEB TOKEN (JWT) ---------                                                 


"""
JWT significa JSON Web Token 🔑.
Es un estándar abierto (RFC 7519) que se usa para autenticación y autorización en aplicaciones web y APIs.

¿Qué es en palabras simples?

Es como un pase digital firmado que permite identificar a un usuario de manera segura.
Cuando un usuario inicia sesión, el servidor genera un token (JWT) y se lo entrega. Ese token contiene información (ejemplo: ID del usuario, roles, permisos) y está firmado para que no pueda ser alterado.

Cada vez que el usuario quiera acceder a un recurso protegido de la API, envía su JWT y el servidor verifica su validez en lugar de pedir usuario y contraseña de nuevo.

ESTRUCTURA DE UN JWT

Un JWT tiene tres partes, separadas por puntos (.):
xxxxx.yyyyy.zzzzz

1. Header (Encabezado)
Contiene el tipo de token (JWT) y el algoritmo de firma (ejemplo: HS256).
{
  "alg": "HS256",
  "typ": "JWT"
}


2. Payload (Carga útil)

- Contiene la información o claims (datos).

Ejemplo:

{
  "sub": "1234567890",
  "name": "Marcos",
  "role": "admin",
  "exp": 1690000000
}

- sub: identificador del usuario.
 
- exp: fecha de expiración.
 
- Otros datos personalizados.

3. Signature (Firma)

Se genera con el header + payload + una clave secreta.
Garantiza que nadie pueda modificar el token sin que sea detectado.


-- Flujo típico de uso --

1. El usuario hace login con email y contraseña.

2. El servidor valida las credenciales y genera un JWT firmado.

3. El cliente (ejemplo: frontend o app móvil) guarda el token (generalmente en localStorage o cookies).

4. Para cada petición a la API, el cliente manda el JWT en el header:

5. El servidor verifica la firma del JWT y, si es válido y no está vencido, da acceso.

"""
# Generador de Token

# Si no tienes instalado la libreria de python en JWT debes de instalarlo con esto: pip install PyJWT
# EL TEMA DE JWT se lo seguira viendo en el archivo userjwt.py

class User(BaseModel):
    email: str
    password: str

@app.post("/login", tags=["Autenticacion"])
async def login(user: User):
    if(user.email == "marcos@gmail.com" and user.password == "12345"):
        token: str = create_token(user.dict())
        print(token)
        return token

# Proteccion de RUTAS

# Los usuarios Autenticados osea que tenga un JWT podran ver la RUTA, usaremos como ej las rutas anteriores

# En la ruta "/movies" esta el ejemplo


# ---------------- CONEXION DE BASE DE DATOS (ORM) --------------------
"""
¿Qué es un ORM?

ORM significa Object Relational Mapping (Mapeo Objeto-Relacional).
Es una técnica que permite trabajar con bases de datos relacionales (como MySQL, PostgreSQL, SQLite) usando objetos y clases en lugar de escribir directamente consultas SQL.

👉 En lugar de hacer:
SELECT * FROM users WHERE id = 1;

Con un ORM en Python puedes hacer:
user = session.query(User).filter_by(id=1).first()


El ORM se encarga de traducir ese código Python a SQL por ti.

✅ Ventajas de usar un ORM:

- Escribes menos SQL manual.

- El código es más legible y cercano a la programación orientada a objetos.

- Permite cambiar de motor de base de datos (ej. SQLite → PostgreSQL) sin cambiar mucho código.

- Facilita validaciones, relaciones y migraciones.

⚠️ Desventaja:

- A veces puede ser más lento que escribir SQL puro en operaciones muy complejas.



¿Qué es SQLAlchemy?

SQLAlchemy es una librería de Python que implementa un ORM muy potente y flexible.
Es uno de los ORM más usados en el ecosistema Python (junto con Django ORM).

Con SQLAlchemy puedes:

Definir modelos en Python (clases que representan tablas).

Mapear relaciones (uno a muchos, muchos a muchos).

Insertar, consultar, actualizar y eliminar registros con métodos de Python.

Usar SQL “puro” si necesitas más control.
"""
# Instalar pip installl pymysql y tambien en pydantic llamar "EmailStr"

# paso 5.

# Crear las tablas en MySQL si no existen
Base.metadata.create_all(bind=engine)




# --------------- DESPLIEGUE -----------

"""
---- 1ra parte ----

1. Crear un repositorio en Github
2. ejecutar en la raiz del proyecto el comando "git init"
3. Crear el archivo .gitignore
4. En el archivo gitignore colocar los archivos y carpetqa para que no se suba
5. Ejecutar el comando "git add ."
6. git commit -m "message"
7. git remote add origin [url-repo]
8. git push -u origin main


-- 2da parte --

1. Ejecutar el comando "python -m pip freeze > requirements.txt"
2. en la libreria de fastapi eliminar la version para que ponga la mas actual
3. en la libreria "annotated-types==0.6.0" colocar una version anterior
4. importar en el archivo "main.py" la libreria llamado "import os"
5. Escribir la siguiente linea de codigo a final del archivo main.py
"""


if __name__ == '__main__':
    port = int(os.environ.get("PORT", 8000))
    uvicorn.run("main:app", host="0.0.0.0", port=port)




