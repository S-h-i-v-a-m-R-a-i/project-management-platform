from sqlalchemy.orm import Session
from app.models.task import Task
from app.models.user import User


def task_update(db: Session, user: User, task: Task) -> bool:
    return task.created_by == user.id or task.assignee_id == user.id


def task_delete(db: Session, user: User, task: Task) -> bool:
    status = getattr(task.status, "value", task.status)
    return status == "Todo" and task.project.owner_id == user.id


def task_completion(db: Session, user: User, task: Task) -> bool:
    if not task.assignee_id:
        return False
    if not task.title.strip() or not task.description.strip():
        return False
    return True
