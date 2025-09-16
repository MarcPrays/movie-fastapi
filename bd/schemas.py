from pydantic import BaseModel, EmailStr

# 3.

# Para crear un usuario (entrada)
class MovieCreate(BaseModel):
    title: str
    overview: str
    year: int
    rating: float 
    category: str 
    # Esto permite poner por defecto una descripcion
    

# Para devolver una pelicula (salida)
class MovieResponse(BaseModel):
    id: int
    title: str
    overview: str
    year: int
    rating: float 
    category: str 

    class Config:
        orm_mode = True  # Permite convertir desde SQLAlchemy a Pydantic
