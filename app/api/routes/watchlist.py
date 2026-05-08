from typing import List

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import insert, select
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.db.schemas import Stock, Watchlist
from app.models.stock import WatchlistCreate, WatchlistDetail, WatchlistItem

router = APIRouter()


@router.get("", response_model=List[WatchlistDetail])
def get_watchlist(db: Session = Depends(get_db)) -> List[WatchlistDetail]:
    watchlist_rows = db.execute(select(Watchlist).order_by(Watchlist.created_at.desc())).scalars().all()
    result = []
    for item in watchlist_rows:
        stock = db.get(Stock, item.ticker)
        if stock is None:
            continue
        result.append(
            WatchlistDetail(
                id=item.id,
                ticker=item.ticker,
                company_name=stock.company_name,
                adjusted_score=stock.adjusted_score,
                rating=stock.rating,
                created_at=item.created_at,
            )
        )
    return result


@router.post("", response_model=WatchlistItem)
def add_watchlist(item: WatchlistCreate, db: Session = Depends(get_db)) -> WatchlistItem:
    ticker = item.ticker.upper()
    stock = db.get(Stock, ticker)
    if stock is None:
        raise HTTPException(status_code=404, detail="Stock not found")

    existing = db.execute(select(Watchlist).where(Watchlist.ticker == ticker)).scalar_one_or_none()
    if existing is not None:
        return WatchlistItem(id=existing.id, ticker=existing.ticker, created_at=existing.created_at)

    watch_entry = Watchlist(ticker=ticker)
    db.add(watch_entry)
    db.commit()
    db.refresh(watch_entry)
    return WatchlistItem(id=watch_entry.id, ticker=watch_entry.ticker, created_at=watch_entry.created_at)


@router.delete("/{ticker}")
def remove_watchlist(ticker: str, db: Session = Depends(get_db)) -> dict:
    ticker = ticker.upper()
    entry = db.execute(select(Watchlist).where(Watchlist.ticker == ticker)).scalar_one_or_none()
    if entry is None:
        raise HTTPException(status_code=404, detail="Watchlist item not found")

    db.delete(entry)
    db.commit()
    return {"detail": "Removed from watchlist"}
