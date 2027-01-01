from fastapi import FastAPI

from app.database import Base, engine
from app.routers import friends, runs, users

Base.metadata.create_all(engine)

app = FastAPI(title="FitTrack API")
app.include_router(users.router)
app.include_router(runs.router)
app.include_router(friends.router)


@app.get("/health")
def health():
    return {"status": "ok"}
