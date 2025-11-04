import json
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from create_table import Recipe, Base 


engine = create_engine("sqlite:///recipes.db")
Session = sessionmaker(bind=engine)
session = Session()


with open("US_recipes_null.Pdf.json", "r", encoding="utf-8") as f:
    data = json.load(f)

count = 0
for recipe in data.values():

    def safe_float(v):
        try:
            if str(v).lower() in ["nan", "none", "null", ""]:
                return None
            return float(v)
        except:
            return None
    def safe_int(v):
        try:
            if str(v).lower() in ["nan", "none", "null", ""]:
                return None
            return int(float(v))
        except:
            return None

    new_recipe = Recipe(
        cuisine=recipe.get("cuisine"),
        title=recipe.get("title"),
        rating=safe_float(recipe.get("rating")),
        prep_time=safe_int(recipe.get("prep_time")),
        cook_time=safe_int(recipe.get("cook_time")),
        total_time=safe_int(recipe.get("total_time")),
        description=recipe.get("description"),
        nutrients=recipe.get("nutrients"),
        serves=recipe.get("serves")
    )
    session.add(new_recipe)
    count += 1

session.commit()
print(f"{count} recipes inserted into the table!")
