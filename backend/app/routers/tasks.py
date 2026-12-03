import math
from fastapi import APIRouter, Depends, Query
from sqlalchemy import or_
from sqlalchemy.orm import Session
from app.authorization.policy_engine import authorize
from app.core.dependencies import get_current_user
from app.core.exceptions import AppError
from app.database.deps import get_db
from app.models.project import Project
from app.models.project_member import ProjectMember
from app.models.task import Task
from app.models.user import User
from app.schemas.enums import TaskPriority, TaskStatus
from app.schemas.task import TaskCreate, TaskUpdate

router = APIRouter(tags=["tasks"])


def task_data(task: Task):
    return {
        "id": task.id,
        "project_id": task.project_id,
        "title": task.title,
        "description": task.description,
        "creator": {"id": task.creator.id, "name": task.creator.name, "email": task.creator.email, "created_at": task.creator.created_at},
        "assignee": None if not task.assignee else {"id": task.assignee.id, "name": task.assignee.name, "email": task.assignee.email, "created_at": task.assignee.created_at},
        "priority": task.priority.value if hasattr(task.priority, "value") else task.priority,
        "status": task.status.value if hasattr(task.status, "value") else task.status,
        "due_date": task.due_date,
        "created_at": task.created_at,
        "updated_at": task.updated_at,
    }


def validate_assignee(db: Session, project: Project, assignee_id: int | None):
    if assignee_id is None:
        return
    member = db.query(ProjectMember).filter_by(project_id=project.id, user_id=assignee_id).first()
    if not member:
        raise AppError(422, "Assignee must be a member of the project")


@router.post("/api/projects/{project_id}/tasks", status_code=201)
def create_task(project_id: int, payload: TaskCreate, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    project = db.get(Project, project_id)
    if not project:
        raise AppError(404, "Project not found")
    authorize(db, user, "create_task", project)
    validate_assignee(db, project, payload.assignee_id)
    task = Task(
        project_id=project_id,
        title=payload.title.strip(),
        description=payload.description.strip(),
        created_by=user.id,
        assignee_id=payload.assignee_id,
        priority=payload.priority,
        status=TaskStatus.todo,
        due_date=payload.due_date,
    )
    db.add(task)
    db.commit()
    db.refresh(task)
    return {"success": True, "message": "Task created", "data": task_data(task)}


@router.get("/api/projects/{project_id}/tasks")
def list_project_tasks(project_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    project = db.get(Project, project_id)
    if not project:
        raise AppError(404, "Project not found")
    authorize(db, user, "view", project)
    tasks = db.query(Task).filter(Task.project_id == project_id).order_by(Task.updated_at.desc()).all()
    return {"success": True, "message": "Tasks retrieved", "data": [task_data(task) for task in tasks]}


@router.get("/api/tasks")
def search_tasks(
    search: str | None = None,
    status: TaskStatus | None = None,
    priority: TaskPriority | None = None,
    project_id: int | None = None,
    page: int = Query(default=1, ge=1),
    limit: int = Query(default=10, ge=1, le=100),
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    member_project_ids = db.query(ProjectMember.project_id).filter(ProjectMember.user_id == user.id)
    owned_project_ids = db.query(Project.id).filter(Project.owner_id == user.id)
    query = db.query(Task).filter(or_(Task.project_id.in_(member_project_ids), Task.project_id.in_(owned_project_ids)))
    if search:
        pattern = f"%{search.strip()}%"
        query = query.filter(or_(Task.title.ilike(pattern), Task.description.ilike(pattern)))
    if status:
        query = query.filter(Task.status == status)
    if priority:
        query = query.filter(Task.priority == priority)
    if project_id:
        accessible = set(row[0] for row in db.query(ProjectMember.project_id).filter(ProjectMember.user_id == user.id).all())
        accessible.update(row[0] for row in db.query(Project.id).filter(Project.owner_id == user.id).all())
        if project_id not in accessible:
            raise AppError(403, "You are not allowed to view tasks from this project")
        query = query.filter(Task.project_id == project_id)
    total = query.count()
    tasks = query.order_by(Task.updated_at.desc()).offset((page - 1) * limit).limit(limit).all()
    return {
        "success": True,
        "message": "Tasks retrieved",
        "data": {
            "tasks": [task_data(task) for task in tasks],
            "page": page,
            "limit": limit,
            "total": total,
            "total_pages": math.ceil(total / limit),
        },
    }


@router.get("/api/tasks/{task_id}")
def get_task(task_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    task = db.get(Task, task_id)
    if not task:
        raise AppError(404, "Task not found")
    authorize(db, user, "view", task.project)
    return {"success": True, "message": "Task retrieved", "data": task_data(task)}


def apply_task_update(db: Session, task: Task, payload: TaskUpdate, user: User):
    authorize(db, user, "update", task)
    if payload.title is not None:
        task.title = payload.title.strip()
    if payload.description is not None:
        task.description = payload.description.strip()
    if "assignee_id" in payload.model_fields_set:
        validate_assignee(db, task.project, payload.assignee_id)
        task.assignee_id = payload.assignee_id
    if payload.priority is not None:
        task.priority = payload.priority
    if payload.status is not None:
        if payload.status == TaskStatus.completed:
            authorize(db, user, "complete", task)
        task.status = payload.status
    if "due_date" in payload.model_fields_set:
        task.due_date = payload.due_date


@router.put("/api/tasks/{task_id}")
def update_task(task_id: int, payload: TaskUpdate, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    task = db.get(Task, task_id)
    if not task:
        raise AppError(404, "Task not found")
    apply_task_update(db, task, payload, user)
    db.commit()
    db.refresh(task)
    return {"success": True, "message": "Task updated", "data": task_data(task)}


@router.patch("/api/tasks/{task_id}")
def patch_task(task_id: int, payload: TaskUpdate, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    task = db.get(Task, task_id)
    if not task:
        raise AppError(404, "Task not found")
    apply_task_update(db, task, payload, user)
    db.commit()
    db.refresh(task)
    return {"success": True, "message": "Task updated", "data": task_data(task)}


@router.delete("/api/tasks/{task_id}")
def delete_task(task_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    task = db.get(Task, task_id)
    if not task:
        raise AppError(404, "Task not found")
    authorize(db, user, "delete", task)
    db.delete(task)
    db.commit()
    return {"success": True, "message": "Task deleted", "data": None}
