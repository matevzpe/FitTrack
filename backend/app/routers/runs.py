"""Tek in tedenska lestvica potrjenih prijateljev."""

from datetime import UTC, datetime, timedelta
from datetime import date as Day

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, ConfigDict, Field, computed_field
from sqlalchemy import ForeignKey, String, func, inspect, select, text
from sqlalchemy.orm import Mapped, Session, mapped_column

from app.database import Base, get_db
from app.models.users import User

try:
    from app.auth import get_current_user_id
except ModuleNotFoundError as exc:
    if exc.name != "app.auth":
        raise

    def get_current_user_id() -> int:
        """Do združitve prijave prepreči vsak dostop."""
        raise HTTPException(503, "Prijava še ni povezana.")


router = APIRouter(prefix="/runs", tags=["Tek"])
db_session = Depends(get_db)


class Run(Base):
    """En tek pripada enemu uporabniku in je privzeto zaseben."""

    __tablename__ = "runs"
    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    date: Mapped[Day]
    distance_km: Mapped[float]
    duration_s: Mapped[int]
    note: Mapped[str | None] = mapped_column(String(500))
    is_shared: Mapped[bool] = mapped_column(default=False)


class RunInput(BaseModel):
    model_config = ConfigDict(extra="forbid")
    date: Day
    distance_km: float = Field(ge=0.001, le=100000, allow_inf_nan=False, strict=True)
    duration_s: int = Field(gt=0, le=2147483647, strict=True)
    note: str | None = Field(default=None, max_length=500)


class Visibility(BaseModel):
    is_shared: bool = Field(strict=True)


class RunView(RunInput):
    model_config = ConfigDict(from_attributes=True)
    id: int
    is_shared: bool

    @computed_field
    @property
    def pace_s(self) -> int:
        """Vrne sekunde na kilometer, zaokrožene na najbližjo sekundo."""
        return int(self.duration_s / self.distance_km + 0.5)


@router.post("", response_model=RunView, status_code=201)
def create_run(
    data: RunInput,
    uid: int = Depends(get_current_user_id),
    db: Session = db_session,
):
    """Shrani tek za prijavljenega uporabnika."""
    run = Run(user_id=uid, **data.model_dump())
    db.add(run)
    db.commit()
    db.refresh(run)
    return run


@router.get("", response_model=list[RunView])
def history(uid: int = Depends(get_current_user_id), db: Session = db_session):
    """Vrne lastne teke od najnovejšega naprej."""
    return db.scalars(
        select(Run).where(Run.user_id == uid).order_by(Run.date.desc(), Run.id.desc())
    ).all()


@router.patch("/{run_id}/share", response_model=RunView)
def share(
    run_id: int,
    data: Visibility,
    uid: int = Depends(get_current_user_id),
    db: Session = db_session,
):
    """Lastniku omogoči deljenje in preklic deljenja."""
    run = db.scalar(select(Run).filter_by(id=run_id, user_id=uid))
    if run is None:
        raise HTTPException(404, "Tek ne obstaja.")
    run.is_shared = data.is_shared
    db.commit()
    db.refresh(run)
    return run


def week(day: Day | None):
    """Vrne ponedeljek in izključujočo zgornjo mejo tedna."""
    day = day or datetime.now(UTC).date()
    start = day - timedelta(days=day.weekday())
    return start, start + timedelta(days=7)


@router.get("/weekly")
def weekly(
    day: Day | None = None,
    uid: int = Depends(get_current_user_id),
    db: Session = db_session,
):
    """Sešteje tudi zasebne teke lastnika."""
    start, end = week(day)
    km = db.scalar(
        select(func.sum(Run.distance_km)).where(
            Run.user_id == uid, Run.date >= start, Run.date < end
        )
    )
    return {"start": start, "distance_km": round(km or 0, 3)}


@router.get("/leaderboard")
def leaderboard(
    day: Day | None = None,
    uid: int = Depends(get_current_user_id),
    db: Session = db_session,
):
    """Primerja le deljene kilometre v obeh smereh potrjenega prijateljstva."""
    if not inspect(db.connection()).has_table("friendships"):
        raise HTTPException(503, "Prijateljstva še niso povezana.")
    friends = db.scalars(
        text("""
        SELECT addressee_id FROM friendships WHERE requester_id=:uid AND status='accepted'
        UNION
        SELECT requester_id FROM friendships WHERE addressee_id=:uid AND status='accepted'
    """),
        {"uid": uid},
    ).all()
    start, end = week(day)
    km = func.sum(Run.distance_km)
    rows = db.execute(
        select(User.username, km)
        .join(Run)
        .where(
            Run.user_id.in_([uid, *friends]),
            Run.is_shared.is_(True),
            Run.date >= start,
            Run.date < end,
        )
        .group_by(User.id, User.username)
        .order_by(km.desc(), User.username)
    )
    return [{"username": name, "distance_km": round(total, 3)} for name, total in rows]
