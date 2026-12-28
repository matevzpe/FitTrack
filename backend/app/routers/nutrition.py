
from datetime import date
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Response
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.meals import Meal
from app.schemas.meals import MealCreate, MealRead


router = APIRouter(prefix="/meals", tags=["Nutrition"])


def get_current_user_id() -> int:
    # tole je zacasno, dokler avtentikacija ni implementirana.
    raise HTTPException(
        status_code=503,
        detail="Authentication is not available yet"
    )


DbSession = Annotated[Session, Depends(get_db)]
CurrentUserId = Annotated[int, Depends(get_current_user_id)]


def get_owned_meal(meal_id: int, user_id: int, db: Session):
    meal = db.scalar(
        select(Meal).where(
            Meal.id == meal_id,
            Meal.user_id == user_id
        )
    )

    if meal is None:
        raise HTTPException(
            status_code=404,
            detail="Meal not found"
        )

    return meal


@router.post("", response_model=MealRead, status_code=201)
def create_meal(
    data: MealCreate,
    db: DbSession,
    user_id: CurrentUserId
):
    meal = Meal(
        **data.model_dump(),
        user_id=user_id
    )

    db.add(meal)
    db.commit()
    db.refresh(meal)

    return meal


@router.get("", response_model=list[MealRead])
def get_meals(
    db: DbSession,
    user_id: CurrentUserId,
    meal_date: date | None = None
):
    query = select(Meal).where(Meal.user_id == user_id)

    if meal_date is not None:
        query = query.where(Meal.meal_date == meal_date)

    query = query.order_by(Meal.meal_date.desc(), Meal.id.desc())

    return db.scalars(query).all()


@router.get("/{meal_id}", response_model=MealRead)
def get_meal(
    meal_id: int,
    db: DbSession,
    user_id: CurrentUserId
):
    return get_owned_meal(meal_id, user_id, db)


@router.put("/{meal_id}", response_model=MealRead)
def update_meal(
    meal_id: int,
    data: MealCreate,
    db: DbSession,
    user_id: CurrentUserId
):
    meal = get_owned_meal(meal_id, user_id, db)

    for key, value in data.model_dump().items():
        setattr(meal, key, value)

    db.commit()
    db.refresh(meal)

    return meal


@router.delete("/{meal_id}", status_code=204)
def delete_meal(
    meal_id: int,
    db: DbSession,
    user_id: CurrentUserId
):
    meal = get_owned_meal(meal_id, user_id, db)

    db.delete(meal)
    db.commit()

    return Response(status_code=204)
