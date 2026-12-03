from sqlalchemy.orm import Session
from app.models.project import Project
from app.models.project_member import ProjectMember
from app.models.user import User


def is_member(db: Session, user: User, project: Project) -> bool:
    if project.owner_id == user.id:
        return True
    return db.query(ProjectMember).filter_by(project_id=project.id, user_id=user.id).first() is not None


def project_visibility(db: Session, user: User, project: Project) -> bool:
    return is_member(db, user, project)


def project_update(db: Session, user: User, project: Project) -> bool:
    return project.owner_id == user.id


def project_delete(db: Session, user: User, project: Project) -> bool:
    return project.owner_id == user.id


def manage_members(db: Session, user: User, project: Project) -> bool:
    return project.owner_id == user.id


def task_creation(db: Session, user: User, project: Project) -> bool:
    return is_member(db, user, project)
