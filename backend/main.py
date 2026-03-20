from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from db.database import engine
from db import models as db_models
from api.routes import valuation, company, health


@asynccontextmanager
async def lifespan(app: FastAPI):
    db_models.Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(
    title="Stock Valuation API",
    description="Intrinsic value calculator for US-listed companies",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(health.router, tags=["Health"])
app.include_router(valuation.router, prefix="/api", tags=["Valuation"])
app.include_router(company.router, prefix="/api", tags=["Company"])
