
from fastapi import Depends, FastAPI, HTTPException
import models
from models import Todos
from database import SessionLocal, engine
from typing import Annotated
from routers import auth,todos


app = FastAPI()

models.Base.metadata.create_all(bind=engine)

app.include_router(auth.router)
app.include_router(todos.router)
