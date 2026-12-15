from contextlib import asynccontextmanager
from fastapi import FastAPI

from src.exceptions.error_handler import register_exception_handlers

from src.database.connection import mongo
from src.routes.competition_routes import router as competition_router
from src.routes.team_routes import router as teams_router
from src.routes.audit_routes import router as audit_router
from src.routes.season_routes import router as season_router
from src.routes.player_routes import router as player_router
from src.routes.match_routes import router as match_router
from src.routes.ranking_routes import router as ranking_router

@asynccontextmanager    
async def lifespan(app: FastAPI):

    try:
        await mongo.connect()
        yield
    finally:
        mongo.close()

app = FastAPI(
    title="FEB Basketball Statistics API",
    description="REST API for FEB basketball statistics and ETL auditing",
    version="1.0.0",
    lifespan=lifespan
)

register_exception_handlers(app)

app.include_router(competition_router)
app.include_router(teams_router)
app.include_router(audit_router)
app.include_router(season_router)
app.include_router(player_router)
app.include_router(match_router)
app.include_router(ranking_router)