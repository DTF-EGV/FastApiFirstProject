from contextlib import asynccontextmanager
from uuid import uuid4
from fastapi import Depends, FastAPI, status
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session, sessionmaker, DeclarativeBase, Mapped, mapped_column

DATABASE_URL = "postgresql+psycopg://postgres:admin@127.0.0.1:15432/postgres"
engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(bind=engine)

class Base(DeclarativeBase):
    pass

class TaskORM(Base):
    __tablename__ = "tasks"
    id: Mapped[int] = mapped_column(primary_key=True)

    title: Mapped[str]
    completed: Mapped[bool] = mapped_column(default=False)

class CategoryORM(Base):
    __tablename__ = "categories"
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str]

@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    yield 




app = FastAPI(lifespan=lifespan)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_methods=["*"],
    allow_headers=["*"],
)

tasks = []
category = []

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

 


class CategorySchema(BaseModel):
    id: str
    name: str

class categoryCreateSchema(BaseModel):
    name: str
class categoryUpdateSchema(BaseModel):
    name: str | None = None

class TaskCreateSchema(BaseModel):
    title: str
    category_id: str | None = None
#uvicorn main:app --port 8080 --reload


class TaskSchema(BaseModel):
    id: str 
    title: str 
    completed: bool
    category_id: str | None = None

def task_orm_to_model (task_orm: TaskORM) -> TaskSchema:
    return TaskSchema(id=str(task_orm.id), title=task_orm.title, completed=task_orm.completed) 


class TaskUpdateSchema(BaseModel):
    title: str | None = None
    completed: bool | None = None
    category_id: str | None = None
tasks: list[TaskSchema] = []

def category_orm_to_model(category_orm: CategoryORM) -> CategorySchema:
    return CategorySchema(id=str(category_orm.id), name=category_orm.name)

@app.get("/categories")
def read_categories(db: Session = Depends(get_db)) -> list[CategorySchema]:
    categories_from_db = db.scalars(select(CategoryORM)).all()
    return [category_orm_to_model(cat) for cat in categories_from_db]

@app.post("/categories", status_code=status.HTTP_201_CREATED)
def create_category(payload: categoryCreateSchema, db: Session = Depends(get_db)) -> CategorySchema:
    new_category = CategoryORM(name=payload.name)
    db.add(new_category)
    db.commit()
    db.refresh(new_category)

    return category_orm_to_model(new_category)

@app.delete("/categories/{category_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_category(category_id: str, db: Session = Depends(get_db)) -> None:
    category_for_delete = db.get(CategoryORM, int(category_id))
    if category_for_delete:
        db.delete(category_for_delete)
        db.commit()            

@app.patch("/categories/{category_id}")
def update_category(category_id: str, payload: categoryUpdateSchema, db: Session = Depends(get_db)) -> CategorySchema:
    category_for_update = db.get(CategoryORM, int(category_id))
    
    if not category_for_update:
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail="Category not found")
    
    if payload.name is not None:
        category_for_update.name = payload.name
        
    db.commit()
    db.refresh(category_for_update)

    return category_orm_to_model(category_for_update)



@app.get("/tasks")
def read_tasks(db: Session = Depends(get_db)) -> list[TaskSchema]:
    tasks_from_db = db.scalars(select(TaskORM)).all()
    return [task_orm_to_model(task) for task in tasks_from_db]


@app.post("/tasks", status_code=status.HTTP_201_CREATED)
def create_task(payload: TaskCreateSchema, db: Session = Depends(get_db)) -> TaskSchema:
    new_task = TaskORM(title=payload.title, completed=False)
    db.add(new_task)
    db.commit()
    db.refresh(new_task)

    return task_orm_to_model(new_task)

@app.patch("/tasks/{task_id}")
def update_task(task_id: str, payload: TaskUpdateSchema, db: Session = Depends(get_db)) -> TaskSchema:
    # 1. Находим задачу в БД
    task_for_update = db.get(TaskORM, int(task_id))
    
    if not task_for_update:
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail="Task not found")
    
    if payload.title is not None:
        task_for_update.title = payload.title
    if payload.completed is not None:
        task_for_update.completed = payload.completed
        
    db.commit()
    db.refresh(task_for_update)

    return task_orm_to_model(task_for_update)


@app.delete("/tasks/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_task(task_id: str, db: Session = Depends(get_db)) -> None:
    task_for_delete = db.get(TaskORM, (task_id))
    if task_for_delete:
        db.delete(task_for_delete)
        db.commit()
#uvicorn main:app --port 8080 --reload