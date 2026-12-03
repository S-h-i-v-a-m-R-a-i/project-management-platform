from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.authorization.policy_engine import authorize
from app.core.dependencies import get_current_user
from app.core.exceptions import AppError
from app.database.deps import get_db
from app.models.project import Project
from app.models.project_member import ProjectMember
from app.models.user import User
from app.schemas.project import ProjectCreate, ProjectUpdate, AddMemberRequest

router = APIRouter(prefix="/api/projects", tags=["projects"])


def project_data(project: Project):
    return {
        "id": project.id,
        "name": project.name,
        "description": project.description,
        "owner": {"id": project.owner.id, "name": project.owner.name, "email": project.owner.email, "created_at": project.owner.created_at},
        "member_count": len(project.members),
        "task_count": len(project.tasks),
        "created_at": project.created_at,
        "updated_at": project.updated_at,
    }


@router.post("", status_code=201)
def create_project(payload: ProjectCreate, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    project = Project(name=payload.name.strip(), description=payload.description.strip(), owner_id=user.id)
    db.add(project)
    db.flush()
    db.add(ProjectMember(project_id=project.id, user_id=user.id))
    db.commit()
    db.refresh(project)
    return {"success": True, "message": "Project created", "data": project_data(project)}


@router.get("")
def list_projects(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    project_ids = db.query(ProjectMember.project_id).filter(ProjectMember.user_id == user.id)
    projects = db.query(Project).filter(Project.id.in_(project_ids)).order_by(Project.updated_at.desc()).all()
    return {"success": True, "message": "Projects retrieved", "data": [project_data(project) for project in projects]}


@router.get("/{project_id}")
def get_project(project_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    project = db.get(Project, project_id)
    if not project:
        raise AppError(404, "Project not found")
    authorize(db, user, "view", project)
    return {"success": True, "message": "Project retrieved", "data": project_data(project)}


@router.put("/{project_id}")
def update_project(project_id: int, payload: ProjectUpdate, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    project = db.get(Project, project_id)
    if not project:
        raise AppError(404, "Project not found")
    authorize(db, user, "update", project)
    if payload.name is not None:
        project.name = payload.name.strip()
    if payload.description is not None:
        project.description = payload.description.strip()
    db.commit()
    db.refresh(project)
    return {"success": True, "message": "Project updated", "data": project_data(project)}


@router.delete("/{project_id}", status_code=200)
def delete_project(project_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    project = db.get(Project, project_id)
    if not project:
        raise AppError(404, "Project not found")
    authorize(db, user, "delete", project)
    db.delete(project)
    db.commit()
    return {"success": True, "message": "Project deleted", "data": None}


@router.get("/{project_id}/members")
def list_members(project_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    project = db.get(Project, project_id)
    if not project:
        raise AppError(404, "Project not found")
    authorize(db, user, "view", project)
    data = [{"id": member.id, "joined_at": member.joined_at, "user": {"id": member.user.id, "name": member.user.name, "email": member.user.email, "created_at": member.user.created_at}} for member in project.members]
    return {"success": True, "message": "Members retrieved", "data": data}


@router.post("/{project_id}/members", status_code=201)
def add_member(project_id: int, payload: AddMemberRequest, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    project = db.get(Project, project_id)
    if not project:
        raise AppError(404, "Project not found")
    authorize(db, user, "manage_members", project)
    target = db.get(User, payload.user_id) if payload.user_id is not None else db.query(User).filter(User.email == (payload.email or "").lower()).first()
    if not target:
        raise AppError(404, "User not found")
    if db.query(ProjectMember).filter_by(project_id=project_id, user_id=target.id).first():
        raise AppError(409, "User is already a project member")
    member = ProjectMember(project_id=project_id, user_id=target.id)
    db.add(member)
    db.commit()
    db.refresh(member)
    return {"success": True, "message": "Member added", "data": {"id": member.id, "joined_at": member.joined_at, "user": {"id": target.id, "name": target.name, "email": target.email, "created_at": target.created_at}}}


@router.delete("/{project_id}/members/{user_id}")
def remove_member(project_id: int, user_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    project = db.get(Project, project_id)
    if not project:
        raise AppError(404, "Project not found")
    authorize(db, user, "manage_members", project)
    if user_id == project.owner_id:
        raise AppError(400, "The project owner cannot be removed")
    member = db.query(ProjectMember).filter_by(project_id=project_id, user_id=user_id).first()
    if not member:
        raise AppError(404, "Project membership not found")
    member_assigned_tasks = [task for task in project.tasks if task.assignee_id == user_id]
    for task in member_assigned_tasks:
        task.assignee_id = None
    db.delete(member)
    db.commit()
    return {"success": True, "message": "Member removed", "data": None}
