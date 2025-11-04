import json, os, re, math
from sqlalchemy import create_engine, Column, Integer, String, Float, Text, JSON
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from dotenv import load_dotenv

load_dotenv()
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./recipes.db")

Base = declarative_base()

class Recipe(Base):
    __tablename__ = "recipes"
    id = Column(Integer, primary_key=True, autoincrement=True)
    cuisine = Column(String(255))
    title = Column(String(1024))
    rating = Column(Float)
    prep_time = Column(Integer)
    cook_time = Column(Integer)
    total_time = Column(Integer)
    description = Column(Text)
    nutrients = Column(JSON)
    serves = Column(String(255))

def is_nan(val):
    if val is None:
        return True
    if isinstance(val, str) and val.strip().lower() in ("nan","none","null",""):
        return True
    if isinstance(val, float) and math.isnan(val):
        return True
    return False

def clean_recipe(r):
    def num(key):
        v = r.get(key)
        if is_nan(v): return None
        try: return int(float(v))
        except: return None
    rating = r.get("rating")
    if is_nan(rating):
        rating = None
    else:
        try: rating = float(rating)
        except: rating = None
    return {
        "cuisine": r.get("cuisine"),
        "title": r.get("title"),
        "rating": rating,
        "prep_time": num("prep_time"),
        "cook_time": num("cook_time"),
        "total_time": num("total_time"),
        "description": r.get("description"),
        "nutrients": r.get("nutrients"),
        "serves": r.get("serves")
    }

def main():
    engine = create_engine(DATABASE_URL)
    Base.metadata.create_all(engine)
    Session = sessionmaker(bind=engine)
    s = Session()

    with open("US_recipes_null.Pdf.json","r",encoding="utf-8") as f:
        data = json.load(f)

    for rec in data.values():
        s.add(Recipe(**clean_recipe(rec)))
    s.commit()
    print("✅ Data imported successfully!")

if __name__ == "__main__":
    main()
