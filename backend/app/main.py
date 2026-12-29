from fastapi import FastAPI

from app.database import Base, engine
from app.models import users  # noqa: F401  (da create_all pozna tabelo)

Base.metadata.create_all(engine)

app = FastAPI(title="FitTrack API")


@app.get("/health")
def health():
    return {"status": "ok"}