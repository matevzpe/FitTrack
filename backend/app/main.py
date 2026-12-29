from fastapi import FastAPI

from app.database import Base, engine
from app.models import meals, users  # noqa: F401
from app.routers import nutrition

Base.metadata.create_all(engine)

app = FastAPI(title="FitTrack API")

app.include_router(nutrition.router)


@app.get("/health")
def health():
    return {"status": "ok"}
