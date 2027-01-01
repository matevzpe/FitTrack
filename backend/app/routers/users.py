from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import or_, select
from sqlalchemy.orm import Session

from app.auth import (
    create_access_token,
    get_current_user,
    hash_password,
    verify_password,
)
from app.database import get_db
from app.models.users import User
from app.schemas.users import Token, UserCreate, UserLogin, UserOut, UserUpdate

router = APIRouter(tags=["users"])


@router.post("/register", response_model=UserOut, status_code=201)
def register(data: UserCreate, db: Annotated[Session, Depends(get_db)]):
    # 1. ali uporabnik že obstaja?
    existing = db.scalar(
        select(User).where(
            or_(User.email == data.email, User.username == data.username)
        )
    )
    if existing:
        raise HTTPException(409, "Email ali uporabniško ime je že zasedeno")

    # 2. ustvari uporabnika z zgoščenim geslom
    user = User(
        email=data.email,
        username=data.username,
        password_hash=hash_password(data.password),
    )

    # 3. shrani in vrni
    db.add(user)
    db.commit()
    db.refresh(user)  # prebere id iz baze
    return user


@router.post("/login", response_model=Token)
def login(data: UserLogin, db: Annotated[Session, Depends(get_db)]):
    user = db.scalar(select(User).where(User.email == data.email))
    if user is None or not verify_password(data.password, user.password_hash):
        raise HTTPException(401, "Napačen email ali geslo")
    return Token(access_token=create_access_token(user.id))


@router.get("/me", response_model=UserOut)
def get_me(user: Annotated[User, Depends(get_current_user)]):
    return user


@router.put("/me", response_model=UserOut)
def update_me(
    data: UserUpdate,
    user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
):
    # exclude_unset: spremeni samo polja, ki jih je uporabnik poslal
    for key, value in data.model_dump(exclude_unset=True).items():
        setattr(user, key, value)
    db.commit()
    db.refresh(user)
    return user
