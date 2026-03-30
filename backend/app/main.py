from fastapi import FastAPI

from app.api.routes import router
from app.db.session import Base, engine


app = FastAPI(title="AI-Based Pothole Detection & Smart Assignment System", version="1.0.0")


@app.on_event("startup")
def startup_event():
    Base.metadata.create_all(bind=engine)


@app.get("/health")
def health_check():
    return {"status": "ok"}


app.include_router(router)
