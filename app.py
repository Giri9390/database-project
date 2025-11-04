from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import create_engine, desc
from sqlalchemy.orm import sessionmaker
from dotenv import load_dotenv
import os
from populate import Recipe, Base
load_dotenv()
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./recipes.db")

engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(bind=engine, autoflush=False)

app = FastAPI(title="Recipes API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://127.0.0.1:5500", 
        "http://localhost:5500",
        "http://127.0.0.1:3000", 
        "http://localhost:3000",
        "*", 
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
@app.get("/api/recipes")
def get_recipes(page: int = 1, limit: int = 10):
    offset = (page - 1) * limit
    with SessionLocal() as session:
        total = session.query(Recipe).count()
        rows = (
            session.query(Recipe)
            .order_by(desc(Recipe.rating))
            .offset(offset)
            .limit(limit)
            .all()
        )

        data = []
        for r in rows:
            data.append({
                "id": r.id,
                "title": r.title,
                "cuisine": r.cuisine,
                "rating": r.rating,
                "prep_time": r.prep_time,
                "cook_time": r.cook_time,
                "total_time": r.total_time,
                "description": r.description,
                "nutrients": r.nutrients,
                "serves": r.serves,
            })

    return {"page": page, "limit": limit, "total": total, "data": data}
@app.get("/api/recipes/search")
def search_recipes(
    title: str = None,
    cuisine: str = None,
    rating: str = None,
    total_time: str = None,
    calories: str = None,
    page: int = 1,
    limit: int = 15,
):
    with SessionLocal() as session:
        q = session.query(Recipe)
        if title:
            q = q.filter(Recipe.title.ilike(f"%{title}%"))
        if cuisine:
            q = q.filter(Recipe.cuisine.ilike(f"%{cuisine}%"))
        if rating:
            try:
                if rating.startswith(">="):
                    q = q.filter(Recipe.rating >= float(rating[2:]))
                elif rating.startswith("<="):
                    q = q.filter(Recipe.rating <= float(rating[2:]))
                else:
                    q = q.filter(Recipe.rating == float(rating))
            except Exception:
                pass
        if total_time:
            try:
                if total_time.startswith("<="):
                    q = q.filter(Recipe.total_time <= int(total_time[2:]))
                elif total_time.startswith(">="):
                    q = q.filter(Recipe.total_time >= int(total_time[2:]))
                else:
                    q = q.filter(Recipe.total_time == int(total_time))
            except Exception:
                pass

        if calories:
            try:
                operator = None
                value = None
                if calories.startswith("<="):
                    operator, value = "<=", int(calories[2:])
                elif calories.startswith(">="):
                    operator, value = ">=", int(calories[2:])
                elif calories.startswith("<"):
                    operator, value = "<", int(calories[1:])
                elif calories.startswith(">"):
                    operator, value = ">", int(calories[1:])
                else:
                    operator, value = "=", int(calories)

                if operator and value is not None:
                    col_expr = f"CAST(json_extract(nutrients, '$.calories') AS INTEGER)"
                    if operator == "<=":
                        q = q.filter(f"{col_expr} <= {value}")
                    elif operator == ">=":
                        q = q.filter(f"{col_expr} >= {value}")
                    elif operator == "<":
                        q = q.filter(f"{col_expr} < {value}")
                    elif operator == ">":
                        q = q.filter(f"{col_expr} > {value}")
                    else:
                        q = q.filter(f"{col_expr} = {value}")
            except Exception:
                pass

        total = q.count()
        rows = (
            q.order_by(desc(Recipe.rating))
            .offset((page - 1) * limit)
            .limit(limit)
            .all()
        )

        data = [
            {
                "id": r.id,
                "title": r.title,
                "cuisine": r.cuisine,
                "rating": r.rating,
                "prep_time": r.prep_time,
                "cook_time": r.cook_time,
                "total_time": r.total_time,
                "description": r.description,
                "nutrients": r.nutrients,
                "serves": r.serves,
            }
            for r in rows
        ]

    return {"page": page, "limit": limit, "total": total, "data": data}
