import json
import os
from sqlalchemy import create_engine, Column, Integer, String, Float, Text, JSON
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker


db_path = "recipes.db"
engine = create_engine(f"sqlite:///{db_path}")
Base = declarative_base()

class Recipe(Base):
    __tablename__ = "recipes"
    id = Column(Integer, primary_key=True, autoincrement=True)
    cuisine = Column(String(255))
    title = Column(String(255))
    rating = Column(Float)
    prep_time = Column(Integer)
    cook_time = Column(Integer)
    total_time = Column(Integer)
    description = Column(Text)
    nutrients = Column(JSON)
    serves = Column(String(255))

Base.metadata.create_all(engine)

print(" Table 'recipes' created successfully in", db_path)
