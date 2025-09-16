from fastapi import Depends, HTTPException, APIRouter
from fastapi.responses import JSONResponse
from bd import schemas
from bd.database import get_db
from bd import crud
from sqlalchemy.orm import Session

routerMovie = APIRouter()

# @app.post → indica que este endpoint acepta solicitudes POST (crear datos).
# response_model=schemas.MovieCreate → especifica que la respuesta seguirá el esquema MovieCreate (valida y limita qué datos se devuelven al cliente).
@routerMovie.post("/crearPelicula/", response_model=schemas.MovieCreate)
# peli: schemas.MovieCreate → el cuerpo de la petición (request body) debe cumplir el esquema MovieCreate (se validará automáticamente).
# db: Session = Depends(get_db) → inyecta una sesión de base de datos usando la dependencia get_db (que abre y cierra la conexión).
async def crear_pelicula(peli: schemas.MovieCreate, db: Session = Depends(get_db)):
# 👉 Llama a la función create_movie del módulo crud, pasándole la sesión de base de datos y los datos de la película (peli).
# Inserta la película en la base de datos.
# Devuelve la película creada como respuesta JSON.
    return crud.create_movie(db, peli)

@routerMovie.get("/verPeliculas/", response_model=list[schemas.MovieResponse])
async def ver_peliculas(db: Session = Depends(get_db)):
    return crud.get_movies(db)


@routerMovie.put("/actualizarPelicula/{id}", response_model=schemas.MovieCreate)
async def actualizar_pelicula(id: int, movie: schemas.MovieCreate, db: Session = Depends(get_db)):
    pelicula_actualizar = crud.update_movie(db, id, movie)
    if not pelicula_actualizar:
        raise HTTPException(status_code=404, detail="Película no encontrada")
    return pelicula_actualizar

@routerMovie.delete("/eliminarPelicula/{id}")
async def eliminar_pelicula(id: int, db: Session = Depends(get_db)):
    pelicula_eliminar = crud.delete_movie(db, id) 
    if not pelicula_eliminar:
        raise HTTPException(status_code=404, detail="Pelicula no encontrada")
    
    return JSONResponse(content={"message": "Pelicula eliminada"})















