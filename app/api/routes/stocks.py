from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import or_, select
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.db.schemas import Stock, StockHistory
from app.models.stock import StockDetail, StockHistoryEntry, StockSummary, StockTopResponse

router = APIRouter()


@router.get("/top", response_model=List[StockTopResponse])
def get_top_stocks(
    limit: int = Query(100, ge=1, le=500),
    db: Session = Depends(get_db),
) -> List[StockTopResponse]:
    """
    Get top-ranked stocks with key investment metrics.
    
    Metrics shown:
    - **Adjusted Score**: Overall AlphaForge ranking (higher = better)
    - **Component Scores**: Quality, Growth, Valuation, Momentum, Safety (breakdown of overall score)
    - **Financial Metrics**: P/E, ROE, Debt ratios (fundamental valuation)
    - **Growth**: 3-year revenue/earnings growth (business momentum)
    - **Margins**: Operating/Net profit margins (profitability)
    - **Momentum**: 12-month price movement (market sentiment)
    - **Risk**: Beta, Volatility, Risk notes (downside protection)
    """
    query = db.execute(
        select(Stock).order_by(Stock.adjusted_score.desc()).limit(limit)
    )
    return [row[0] for row in query.fetchall()]


@router.get("/search", response_model=List[StockSummary])
def search_stocks(
    q: str = Query(..., min_length=1),
    limit: int = Query(50, ge=1, le=200),
    db: Session = Depends(get_db),
) -> List[StockSummary]:
    query = db.execute(
        select(Stock)
        .where(
            or_(
                Stock.ticker.ilike(f"%{q}%"),
                Stock.company_name.ilike(f"%{q}%"),
            )
        )
        .order_by(Stock.adjusted_score.desc())
        .limit(limit)
    )
    return [row[0] for row in query.fetchall()]


@router.get("/sectors")
def get_sectors(db: Session = Depends(get_db)) -> List[dict]:
    rows = db.execute(
        select(Stock.sector, Stock.industry)
        .distinct()
        .order_by(Stock.sector)
    ).fetchall()
    sectors = {}
    for sector, industry in rows:
        if sector is None:
            continue
        sectors.setdefault(sector, set()).add(industry or "Unknown")
    return [{"sector": name, "industries": sorted(list(industries))} for name, industries in sectors.items()]


@router.get("/{ticker}", response_model=StockDetail)
def get_stock_detail(ticker: str, db: Session = Depends(get_db)) -> StockDetail:
    stock = db.get(Stock, ticker.upper())
    if stock is None:
        raise HTTPException(status_code=404, detail="Stock not found")
    return stock


@router.get("/{ticker}/score-history", response_model=List[StockHistoryEntry])
def get_score_history(ticker: str, db: Session = Depends(get_db)) -> List[StockHistoryEntry]:
    rows = db.execute(
        select(StockHistory)
        .where(StockHistory.ticker == ticker.upper())
        .order_by(StockHistory.score_date.desc())
        .limit(50)
    ).scalars().all()
    if not rows:
        raise HTTPException(status_code=404, detail="Score history not found")
    return rows
