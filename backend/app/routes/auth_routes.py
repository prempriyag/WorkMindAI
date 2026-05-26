from fastapi import (APIRouter, Depends, HTTPException, status)
from sqlalchemy.orm import Session
from app.database.deps import get_db
from app.models.user import User
from app.schemas.user_schema import (UserLogin, UserRegistration, TokenResponse)
from app.utils.jwt_handler import create_access_token
from app.utils.security import (verify_password, get_password_hash)

router = APIRouter(prefix="/auth", tags=["Authentication"])

@router.post("/register")
def register_user(
    user: UserRegistration,
    db: Session = Depends(get_db)
):
    existing_user = db.query(User).filter(User.email == user.email).first()
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered"
        )
    new_user = User(
            name=user.name,
            email=user.email,
            hashed_password=get_password_hash(user.password))
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return {
                "message": "User registered successfully"
            }

@router.post("/login", response_model=TokenResponse)
def login_user(
    credentials: UserLogin,
    db: Session = Depends(get_db)
):
    db_user = db.query(User).filter(User.email == credentials.email).first()
    if not db_user or not verify_password(credentials.password, db_user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password"
        )
    access_token = create_access_token(data={"sub": db_user.email, "role": db_user.role})
    return {
        "access_token": access_token,
        "token_type": "bearer",
        # "user": UserResponse.from_orm(db_user)
    }

