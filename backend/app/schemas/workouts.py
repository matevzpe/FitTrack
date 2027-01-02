from datetime import date as Day

from pydantic import BaseModel, ConfigDict, Field


class WorkoutCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    date: Day
    plan_id: int | None = Field(default=None, gt=0)


class WorkoutRead(WorkoutCreate):
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
    is_shared: bool


class WorkoutSetCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    exercise_id: int = Field(gt=0)
    set_number: int = Field(gt=0)
    reps: int = Field(gt=0)
    weight_kg: float = Field(ge=0, allow_inf_nan=False)


class WorkoutSetRead(WorkoutSetCreate):
    model_config = ConfigDict(from_attributes=True)

    id: int
    workout_id: int


class WorkoutDetail(WorkoutRead):
    sets: list[WorkoutSetRead]