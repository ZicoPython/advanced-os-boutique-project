from contextlib import asynccontextmanager
from fastapi import Depends, FastAPI, HTTPException
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session
from src.app.api.routes import accounts, catalog, orders
from src.app.db.session import SessionLocal, engine, get_db
from src.app.core.config import settings
from src.app.services.admin_bootstrap import ensure_admin
from src.app.observability.telemetry import RequestTelemetry, Telemetry

telemetry = Telemetry()
telemetry.instrument_database(engine)

@asynccontextmanager
async def lifespan(_app: FastAPI):
    if settings.admin_email:
        with SessionLocal() as db:
            ensure_admin(db, settings.admin_email, settings.admin_password)
    try:
        yield
    finally:
        telemetry.shutdown()


app = FastAPI(
    title="Boutique Web API",
    description="A small MySQL-backed shop API for the Advanced Operating Systems project.",
    version="1.0.0",
    lifespan=lifespan,
)
app.add_middleware(RequestTelemetry, telemetry=telemetry)
app.include_router(accounts.router)
app.include_router(catalog.router)
app.include_router(orders.router)
app.include_router(orders.admin_router)


@app.get("/health", tags=["operations"])
def health(db: Session = Depends(get_db)):
    # Report healthy only when the database connection used by the API works.
    try:
        db.execute(text("SELECT 1"))
    except SQLAlchemyError:
        raise HTTPException(status_code=503, detail="Database is unavailable")
    return {"status": "ok"}
