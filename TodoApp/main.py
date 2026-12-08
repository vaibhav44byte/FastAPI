from fastapi import Depends, FastAPI
from requests import Session
import models
from models import Todos
from database import SessionLocal, engine
from typing import Annotated


app = FastAPI()

models.Base.metadata.create_all(bind=engine)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@app.get('/')
async def read_all(db:Annotated[Session, Depends(get_db)]):
    todos = db.query(Todos).all()
    return todos