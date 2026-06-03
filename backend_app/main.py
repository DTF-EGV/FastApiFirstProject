from uuid import uuid4
from fastapi import FastAPI, status
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_methods=["*"],
    allow_headers=["*"],
)

tasks = []
category = []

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


class TaskUpdateSchema(BaseModel):
    title: str | None = None
    completed: bool | None = None
    category_id: str | None = None
tasks: list[TaskSchema] = []

@app.get("/categories")
def read_categories() -> list[CategorySchema]:
    return category

@app.post("/categories", status_code=status.HTTP_201_CREATED)
def create_category(payload: categoryCreateSchema):
    new_category = CategorySchema(
        id=str(uuid4()),
        name=payload.name
    )

    category.append(new_category)

    return new_category

@app.delete("/categories/{category_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_category(category_id: str):
    for cat in category:
        if cat.id == category_id:
            category.remove(cat)
            return                

@app.patch("/categories/{category_id}")
def update_category(category_id: str, payload: categoryUpdateSchema):
    for cat in category:
        if cat.id == category_id:
            if payload.name is not None:
                cat.name = payload.name
            return cat



@app.get("/tasks")
def read_tasks() -> list[TaskSchema]:
    return tasks


@app.post("/tasks", status_code=status.HTTP_201_CREATED)
def create_task(payload: TaskCreateSchema):
    new_task = TaskSchema(
        id=str(uuid4()),
        title=payload.title,
        completed=False,
        category_id=payload.category_id
    )

    tasks.append(new_task)

    return new_task

@app.patch("/tasks/{task_id}")
def update_task(task_id: str, payload: TaskUpdateSchema):
    for task in tasks:
        if task.id == task_id:
            if payload.title is not None:
                task.title = payload.title
            if payload.completed is not None:
                task.completed = payload.completed
            if payload.category_id is not None:
                task.category_id = payload.category_id

            return task


@app.delete("/tasks/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_task(task_id):
    for task in tasks:
        if task.id == task_id:
            tasks.remove(task)
