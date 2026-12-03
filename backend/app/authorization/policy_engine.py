from sqlalchemy.orm import Session
from app.models.project import Project
from app.models.task import Task
from app.models.user import User
from app.authorization import project_policies, task_policies
from app.authorization.authorization_errors import forbidden


POLICIES = {
    ("project", "view"): project_policies.project_visibility,
    ("project", "update"): project_policies.project_update,
    ("project", "delete"): project_policies.project_delete,
    ("project", "manage_members"): project_policies.manage_members,
    ("project", "create_task"): project_policies.task_creation,
    ("task", "update"): task_policies.task_update,
    ("task", "delete"): task_policies.task_delete,
    ("task", "complete"): task_policies.task_completion,
}


def authorize(db: Session, user: User, action: str, resource: Project | Task) -> None:
    resource_type = "project" if isinstance(resource, Project) else "task"
    policy = POLICIES.get((resource_type, action))
    if policy is None:
        raise forbidden("Unsupported authorization action")
    if not policy(db, user, resource):
        raise forbidden()
