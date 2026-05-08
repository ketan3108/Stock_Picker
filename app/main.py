from fastapi import FastAPI
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.routes import refresh as refresh_router
from app.api.routes import screener as screener_router
from app.api.routes import stocks as stocks_router
from app.api.routes import watchlist as watchlist_router
from app.config import settings
from app.db.database import SessionLocal, init_db
from app.db.schemas import Stock
from app.services.scoring_service import load_csv_to_db


app = FastAPI(
    title="AlphaForge Stock Screener Backend",
    description="Backend API for US stock scoring, filtering, and watchlist management.",
    version="0.1.0",
)


@app.on_event("startup")
def startup_event() -> None:
    init_db()

    if settings.RESULT_CSV.exists():
        with SessionLocal() as db:
            existing_stock = db.execute(select(Stock).limit(1)).scalar_one_or_none()
            if existing_stock is None:
                load_csv_to_db(db)


app.include_router(stocks_router.router, prefix="/stocks", tags=["stocks"])
app.include_router(screener_router.router, prefix="/stocks/screener", tags=["screener"])
app.include_router(watchlist_router.router, prefix="/stocks/watchlist", tags=["watchlist"])
app.include_router(refresh_router.router, prefix="/stocks/refresh", tags=["refresh"])
