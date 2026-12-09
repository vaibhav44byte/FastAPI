from pydantic import BaseModel,Field,model_validator,computed_field
from fastapi import FastAPI, Path, HTTPException, Query
from fastapi import Depends, FastAPI, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session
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


class TodoRequest(BaseModel):
    title: str = Field(min_length=3, max_length=100)
    description: str = Field(min_length=3, max_length=100)
    priority: int = Field(gt=0)
    complete: bool
    

# get todo by id 
@app.get('/todo/{todo_id}')
async def read_todo(db: Annotated[Session, Depends(get_db)], todo_id: int=Path(gt=0)):
    todo_model = db.query(Todos).filter(Todos.id == todo_id).first()
    if todo_model is not None:
        return todo_model
    raise HTTPException(status_code=404, detail=f'Todo item with id {todo_id} not found')



# post req uest to create a new todo item
@app.post('/todo',status_code=201)
async def create_todo(db : Annotated[Session, Depends(get_db)], todo_request: TodoRequest):
    todo_model = Todos(**todo_request.model_dump())
    db.add(todo_model)
    db.commit()
    return todo_model