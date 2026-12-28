
from datetime import date
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class MealCreate(BaseModel):
    model_config = ConfigDict(
        str_strip_whitespace=True,
        extra="forbid",
        allow_inf_nan=False
    )

    name: str = Field(min_length=1, max_length=150)
    meal_type: Literal["breakfast", "lunch", "dinner", "snack"]
    meal_date: date

    calories: float = Field(ge=0)
    protein_g: float = Field(ge=0)
    carbs_g: float = Field(ge=0)
    fat_g: float = Field(ge=0)


class MealRead(MealCreate):
    model_config = ConfigDict(from_attributes=True)

    id: int
