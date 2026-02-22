from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.api.routes import router as research_router
from app.core.config import settings
from app.db.models import ResearchReport
from app.db.session import Base, engine

@asynccontextmanager
async def lifespan(_: FastAPI):
    Base.metadata.create_all(bind=engine, tables=[ResearchReport.__table__])
    yield

app = FastAPI(title=settings.app_name,lifespan=lifespan)
app.include_router(research_router)


@app.get("/health")
def health() -> dict:
    return {"status":"ok","service":settings.app_name}

