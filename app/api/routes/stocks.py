from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import or_, select
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.db.schemas import Stock, StockHistory
from app.models.stock import (
    StockDetail, StockHistoryEntry, StockSummary, StockTopResponse,
    EnhancedStockDetail, RealTimeData, TechnicalIndicators, NewsSentiment,
    ValidationResult, SectorComparison
)
from app.services.realtime_service import RealTimeDataService
from app.services.ai_validation import AIValidationService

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
    """Get sectors with industries and performance data"""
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

    # Get sector performance
    sector_performance = RealTimeDataService.get_sector_performance() or {}

    result = []
    for sector_name, industries in sectors.items():
        performance = sector_performance.get(sector_name, 0)
        result.append({
            "sector": sector_name,
            "industries": sorted(list(industries)),
            "performance_1m": round(performance, 2),
            "performance_trend": "UP" if performance > 0 else "DOWN" if performance < 0 else "FLAT"
        })

    return result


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


@router.get("/{ticker}/realtime", response_model=RealTimeData)
def get_realtime_data(ticker: str) -> RealTimeData:
    """Get real-time price and market data for a stock"""
    data = RealTimeDataService.get_current_price(ticker.upper())
    if data is None:
        raise HTTPException(status_code=404, detail="Real-time data not available")
    return RealTimeData(**data)


@router.get("/{ticker}/technicals", response_model=TechnicalIndicators)
def get_technical_indicators(ticker: str) -> TechnicalIndicators:
    """Get technical analysis indicators for a stock"""
    data = RealTimeDataService.get_technical_indicators(ticker.upper())
    if data is None:
        raise HTTPException(status_code=404, detail="Technical data not available")
    return TechnicalIndicators(**data)


@router.get("/{ticker}/news-sentiment", response_model=NewsSentiment)
def get_news_sentiment(ticker: str) -> NewsSentiment:
    """Get recent news and sentiment analysis for a stock"""
    data = RealTimeDataService.get_news_sentiment(ticker.upper())
    if data is None:
        raise HTTPException(status_code=404, detail="News data not available")
    return NewsSentiment(**data)


@router.get("/{ticker}/validate", response_model=ValidationResult)
def validate_stock_pick(ticker: str, db: Session = Depends(get_db)) -> ValidationResult:
    """AI-powered validation of a stock pick"""
    stock = db.get(Stock, ticker.upper())
    if stock is None:
        raise HTTPException(status_code=404, detail="Stock not found")

    # Convert stock to dict for validation
    fundamentals = {
        'pe_ratio': stock.pe,
        'total_debt_to_equity': stock.debt_to_equity,
        'roic': stock.roic,
        'revenue_growth_3y': stock.revenue_growth_3y,
        'current_ratio': stock.current_ratio
    }

    validation = AIValidationService.validate_stock_pick(fundamentals, ticker.upper())
    return ValidationResult(**validation)


@router.get("/{ticker}/enhanced", response_model=EnhancedStockDetail)
def get_enhanced_stock_detail(ticker: str, db: Session = Depends(get_db)) -> EnhancedStockDetail:
    """Get comprehensive stock analysis with real-time data and AI validation"""
    stock = db.get(Stock, ticker.upper())
    if stock is None:
        raise HTTPException(status_code=404, detail="Stock not found")

    # Get real-time data
    realtime_data = RealTimeDataService.get_current_price(ticker.upper())
    technicals = RealTimeDataService.get_technical_indicators(ticker.upper())
    news_sentiment = RealTimeDataService.get_news_sentiment(ticker.upper())

    # Get validation
    fundamentals = {
        'pe_ratio': stock.pe,
        'total_debt_to_equity': stock.debt_to_equity,
        'roic': stock.roic,
        'revenue_growth_3y': stock.revenue_growth_3y,
        'current_ratio': stock.current_ratio
    }
    validation = AIValidationService.validate_stock_pick(fundamentals, ticker.upper())

    # Get sector comparison
    sector_comparison = AIValidationService.get_sector_comparison(ticker.upper(), stock.sector, fundamentals)

    # Generate investment thesis
    investment_thesis = AIValidationService.generate_investment_thesis(fundamentals, validation, ticker.upper())

    # Build enhanced response
    enhanced_data = {
        **stock.__dict__,
        "realtime_data": RealTimeData(**realtime_data) if realtime_data else None,
        "technical_indicators": TechnicalIndicators(**technicals) if technicals else None,
        "news_sentiment": NewsSentiment(**news_sentiment) if news_sentiment else None,
        "validation": ValidationResult(**validation),
        "sector_comparison": SectorComparison(**sector_comparison),
        "investment_thesis": investment_thesis
    }

    return EnhancedStockDetail(**enhanced_data)
