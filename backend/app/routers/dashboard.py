from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.core.dependencies import get_current_user
from app.database.deps import get_db
from app.models.project import Project
from app.models.project_member import ProjectMember
from app.models.task import Task
from app.models.user import User
from app.schemas.enums import TaskStatus

router = APIRouter(prefix="/api/dashboard", tags=["dashboard"])


@router.get("/stats")
def dashboard_stats(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    member_project_ids = [row[0] for row in db.query(ProjectMember.project_id).filter(ProjectMember.user_id == user.id).all()]
    owned_project_ids = [row[0] for row in db.query(Project.id).filter(Project.owner_id == user.id).all()]
    project_ids = list(set(member_project_ids + owned_project_ids))
    projects = db.query(Project).filter(Project.id.in_(project_ids)).all()
    tasks = db.query(Task).filter(Task.project_id.in_(project_ids)).all() if project_ids else []
    active_projects = sum(1 for project in projects if any(task.status != TaskStatus.completed for task in project.tasks))
    completed_tasks = sum(1 for task in tasks if task.status == TaskStatus.completed)
    pending_tasks = sum(1 for task in tasks if task.status != TaskStatus.completed)
    return {
        "success": True,
        "message": "Dashboard statistics",
        "data": {
            "total_projects": len(projects),
            "active_projects": active_projects,
            "total_tasks": len(tasks),
            "completed_tasks": completed_tasks,
            "pending_tasks": pending_tasks,
        },
    }
