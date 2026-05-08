from typing import List

from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.db.schemas import Stock
from app.models.stock import ScreenerRequest, StockSummary

router = APIRouter()


@router.post("", response_model=List[StockSummary])
def run_screener(request: ScreenerRequest, db: Session = Depends(get_db)) -> List[StockSummary]:
    query = select(Stock)

    if request.min_score is not None:
        query = query.where(Stock.adjusted_score >= request.min_score)

    if request.min_quality is not None:
        query = query.where(Stock.quality_score >= request.min_quality)

    if request.min_safety is not None:
        query = query.where(Stock.safety_score >= request.min_safety)

    if request.sector:
        query = query.where(Stock.sector.ilike(request.sector))

    if request.industry:
        query = query.where(Stock.industry.ilike(request.industry))

    if request.above_200dma is not None:
        query = query.where(Stock.above_200dma == (1 if request.above_200dma else 0))

    if request.max_debt_to_equity is not None:
        query = query.where(Stock.debt_to_equity <= request.max_debt_to_equity)

    if request.min_market_cap is not None:
        query = query.where(Stock.market_cap >= request.min_market_cap)

    if request.final_pick_only:
        query = query.where(Stock.final_pick.is_(True))

    if request.exclude_hard_rejects:
        query = query.where(Stock.hard_reject.is_(False))

    query = query.order_by(Stock.adjusted_score.desc()).limit(request.limit)
    result = db.execute(query).scalars().all()
    return result
