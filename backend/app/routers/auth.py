from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.core.exceptions import AppError
from app.core.security import create_access_token, hash_password, verify_password
from app.core.dependencies import get_current_user
from app.database.deps import get_db
from app.models.user import User
from app.schemas.auth import LoginRequest, RegisterRequest, TokenResponse
from app.schemas.user import UserResponse

router = APIRouter(prefix="/api/auth", tags=["authentication"])


@router.post("/register", status_code=201)
def register(payload: RegisterRequest, db: Session = Depends(get_db)):
    if db.query(User).filter(User.email == str(payload.email).lower()).first():
        raise AppError(409, "A user with this email already exists")
    user = User(name=payload.name.strip(), email=str(payload.email).lower(), password_hash=hash_password(payload.password))
    db.add(user)
    db.commit()
    db.refresh(user)
    return {"success": True, "message": "Registration successful", "data": UserResponse.model_validate(user)}


@router.post("/login")
def login(payload: LoginRequest, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == str(payload.email).lower()).first()
    if not user or not verify_password(payload.password, user.password_hash):
        raise AppError(401, "Invalid email or password")
    token = create_access_token(user.id)
    return {
        "success": True,
        "message": "Login successful",
        "data": {"access_token": token, "token_type": "bearer", "user": UserResponse.model_validate(user)},
    }


@router.post("/logout")
def logout(user: User = Depends(get_current_user)):
    return {"success": True, "message": "Logout successful", "data": None}


@router.get("/me")
def me(user: User = Depends(get_current_user)):
    return {"success": True, "message": "Current user", "data": UserResponse.model_validate(user)}
