# 4. 

from sqlalchemy.orm import Session
from bd.models import Movie
from bd.schemas import MovieCreate

# Define la función create_movie.
# db: Session → recibe la sesión de base de datos.
# movie: MovieCreate → recibe un objeto validado con Pydantic que contiene los datos de la película a crear.
def create_movie(db: Session, movie: MovieCreate):
    # 👉 Crea un objeto del modelo Movie (un registro nuevo) usando los datos que llegaron en el esquema MovieCreate.
    db_movie = Movie(title=movie.title, overview=movie.overview, year=movie.year, rating=movie.rating, category=movie.category)
# 👉 Agrega ese objeto a la sesión (db).
# ⚠️ Todavía no se guarda en la base de datos, solo queda “pendiente”.
    db.add(db_movie)
# 👉 Confirma (guarda) los cambios en la base de datos.
# Aquí sí se ejecuta el INSERT en MySQL.
    db.commit()
# 👉 Refresca el objeto db_movie con los datos más recientes de la base de datos.
# Por ejemplo, actualiza el id autogenerado.
    db.refresh(db_movie)
# 👉 Devuelve el objeto recién creado (ya con su id y demás datos completos).
    return db_movie

def get_movies(db: Session):
    return db.query(Movie).all()

def get_movie(db: Session, movie_id: int):
    # Busca un registro en la tabla movies donde el id sea igual a movie_id.
    # Devuelve solo el primer resultado o None si no existe.
    return db.query(Movie).filter(Movie.id == movie_id).first()


def update_movie(db: Session, movie_id: int, movie: MovieCreate):
    # Buscar la película en la BD
    movie_update = db.query(Movie).filter(Movie.id == movie_id).first()
    # 2. Si no existe, devolver None
    if not movie_update:
        return None

    # 3. Actualizar los campos con los nuevos valores
    movie_update.title = movie.title
    movie_update.overview = movie.overview
    movie_update.year = movie.year
    movie_update.rating = movie.rating
    movie_update.category = movie.category

    # 4. Guardar cambios en la BD
    db.commit()
    db.refresh(movie_update)

    # 5. Retornar el objeto actualizado
    return movie_update


def delete_movie(db: Session, movie_id: int):
    movie = db.query(Movie).filter(Movie.id == movie_id).first()
    if movie:        
        db.delete(movie)
        db.commit()
        return True
    return False




