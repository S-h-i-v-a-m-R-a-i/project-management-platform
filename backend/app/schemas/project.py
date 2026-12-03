from datetime import datetime
from pydantic import BaseModel, Field
from app.schemas.user import UserResponse


class ProjectCreate(BaseModel):
    name: str = Field(min_length=1, max_length=150)
    description: str = Field(default="", max_length=5000)


class ProjectUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=150)
    description: str | None = Field(default=None, max_length=5000)


class ProjectMemberResponse(BaseModel):
    id: int
    joined_at: datetime
    user: UserResponse

    model_config = {"from_attributes": True}


class ProjectResponse(BaseModel):
    id: int
    name: str
    description: str
    owner: UserResponse
    member_count: int = 0
    task_count: int = 0
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class AddMemberRequest(BaseModel):
    user_id: int | None = None
    email: str | None = None
