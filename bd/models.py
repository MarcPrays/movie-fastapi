from sqlalchemy import Column, Float, Integer, String
from bd.database import Base

# 2.

class Movie(Base):
    __tablename__ = "movies"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(50), nullable=False)
    overview = Column(String(60), nullable=False)
    year = Column(Integer, nullable=False)
    rating = Column(Float, nullable=False)  # <-- CORRECTO
    category = Column(String(21), nullable= False)
