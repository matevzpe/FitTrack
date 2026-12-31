"""Izolirani API testi brez povezave s skupno bazo."""

import os

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, text
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool

os.environ.setdefault("DATABASE_URL", "sqlite://")
os.environ.setdefault("JWT_SECRET", "test-only" * 5)

from app.routers import runs  # noqa: E402

data = dict(date="2026-12-31", distance_km=5, duration_s=1500)


@pytest.fixture()
def api():
    engine = create_engine(
        "sqlite://", poolclass=StaticPool, connect_args={"check_same_thread": False}
    )
    runs.Base.metadata.create_all(
        engine, tables=[runs.User.__table__, runs.Run.__table__]
    )
    app = FastAPI()
    app.include_router(runs.router)
    with Session(engine) as db, TestClient(app) as client:
        for i in range(1, 5):
            db.add(
                runs.User(
                    id=i, username=f"u{i}", email=f"{i}@example.org", password_hash="x"
                )
            )
        db.commit()
        app.dependency_overrides[runs.get_db] = lambda: db
        app.dependency_overrides[runs.get_current_user_id] = lambda: 1
        yield client, db
    engine.dispose()


def test_create(api):
    client, _ = api
    res = client.post("/runs", json=data)
    assert res.status_code == 201
    assert res.json()["pace_s"] == 300
    assert not res.json()["is_shared"]
    assert client.get("/runs").json() == [res.json()]


@pytest.mark.parametrize(
    "change",
    [
        {"distance_km": -1},
        {"distance_km": 0},
        {"duration_s": 0},
        {"user_id": 2},
        {"is_shared": True},
    ],
)
def test_invalid(api, change):
    assert api[0].post("/runs", json=data | change).status_code == 422


def test_week(api):
    client, _ = api
    for day in ("2026-12-27", "2026-12-28", "2027-01-03", "2027-01-04"):
        client.post("/runs", json=data | {"date": day})
    assert client.get("/runs/weekly?day=2027-01-01").json()["distance_km"] == 10
    assert client.get("/runs").json()[0]["date"] == "2027-01-04"


def test_privacy(api):
    client, db = api
    db.add(
        runs.Run(user_id=2, date=runs.Day(2026, 12, 31), duration_s=100, distance_km=1)
    )
    db.commit()
    assert client.get("/runs").json() == []
    assert client.patch("/runs/1/share", json={"is_shared": True}).status_code == 404


def test_friends(api):
    client, db = api
    url = "/runs/leaderboard?day=2026-12-31"
    assert client.get(url).status_code == 503
    db.execute(
        text(
            "CREATE TABLE friendships(requester_id INT, addressee_id INT, status TEXT)"
        )
    )
    db.execute(
        text(
            "INSERT INTO friendships VALUES (1,2,'accepted'),(3,1,'accepted'),(1,4,'pending')"
        )
    )
    for i in (2, 3, 4):
        for shared in (True, False):
            db.add(
                runs.Run(
                    user_id=i,
                    date=runs.Day(2026, 12, 31),
                    duration_s=500,
                    distance_km=i,
                    is_shared=shared,
                )
            )
    db.commit()
    rid = client.post("/runs", json=data).json()["id"]
    for shared in (True, False):
        assert (
            client.patch(f"/runs/{rid}/share", json={"is_shared": shared}).status_code
            == 200
        )
        assert [r["distance_km"] for r in client.get(url).json()] == (
            [5, 3, 2] if shared else [3, 2]
        )
