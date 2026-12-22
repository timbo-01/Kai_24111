from fastapi import FastAPI, Depends, HTTPException, status
from sqlalchemy.orm import Session

from database import Base, engine, get_db
import crud
import schemas

Base.metadata.create_all(bind=engine)

app = FastAPI(title="To-Do API", version="1.0")


@app.post(
    "/tasks",
    response_model=schemas.TaskOut,
    status_code=status.HTTP_201_CREATED,
    summary="Создать задачу",
)
def create_task(payload: schemas.TaskCreate, db: Session = Depends(get_db)):
    return crud.create_task(db, payload)


@app.get(
    "/tasks",
    response_model=list[schemas.TaskOut],
    summary="Список всех задач",
)
def list_tasks(completed: bool | None = None, db: Session = Depends(get_db)):
    return crud.get_tasks(db, completed=completed)


@app.get(
    "/tasks/{task_id}",
    response_model=schemas.TaskOut,
    summary="Получить задачу по ID",
)
def get_task(task_id: int, db: Session = Depends(get_db)):
    task = crud.get_task(db, task_id)
    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Задача не найдена",
        )
    return task


@app.patch(
    "/tasks/{task_id}",
    response_model=schemas.TaskOut,
    summary="Обновить задачу",
)
def update_task(
    task_id: int,
    payload: schemas.TaskUpdate,
    db: Session = Depends(get_db),
):
    task = crud.get_task(db, task_id)
    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Задача не найдена",
        )
    return crud.update_task(db, task, payload)


@app.delete(
    "/tasks/{task_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Удалить задачу",
)
def delete_task(task_id: int, db: Session = Depends(get_db)):
    task = crud.get_task(db, task_id)
    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Задача не найдена",
        )
    crud.delete_task(db, task)
    return None