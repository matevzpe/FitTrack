from fastapi import FastAPI

from app.database import Base, engine
from app.models import users  # noqa: F401  (da create_all pozna tabelo)
from app.routers import runs

Base.metadata.create_all(engine)

app = FastAPI(title="FitTrack API")
app.include_router(runs.router)


@app.get("/health")
def health():
    return {"status": "ok"}
