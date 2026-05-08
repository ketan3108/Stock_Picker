from datetime import datetime

from sqlalchemy import Boolean, Column, DateTime, Float, Integer, String
from sqlalchemy.ext.declarative import declarative_base


Base = declarative_base()


class Stock(Base):
    __tablename__ = "stocks"

    ticker = Column(String, primary_key=True, index=True)
    company_name = Column(String, nullable=True)
    exchange = Column(String, nullable=True)
    sector = Column(String, nullable=True)
    industry = Column(String, nullable=True)

    market_cap = Column(Float, nullable=True)
    avg_daily_dollar_volume = Column(Float, nullable=True)

    quality_score = Column(Float, nullable=True)
    growth_score = Column(Float, nullable=True)
    valuation_score = Column(Float, nullable=True)
    momentum_score = Column(Float, nullable=True)
    safety_score = Column(Float, nullable=True)
    raw_score = Column(Float, nullable=True)
    penalty_score = Column(Float, nullable=True)
    adjusted_score = Column(Float, nullable=True)
    rating = Column(String, nullable=True)
    final_pick = Column(Boolean, default=False)
    hard_reject = Column(Boolean, default=False)
    risk_notes = Column(String, nullable=True)
    score_date = Column(DateTime, nullable=True)

    roe = Column(Float, nullable=True)
    roa = Column(Float, nullable=True)
    gross_margin = Column(Float, nullable=True)
    operating_margin = Column(Float, nullable=True)
    net_margin = Column(Float, nullable=True)
    ebitda_margin = Column(Float, nullable=True)

    revenue_growth = Column(Float, nullable=True)
    earnings_growth = Column(Float, nullable=True)
    earnings_quarterly_growth = Column(Float, nullable=True)

    pe = Column(Float, nullable=True)
    forward_pe = Column(Float, nullable=True)
    price_to_book = Column(Float, nullable=True)
    price_to_sales = Column(Float, nullable=True)
    ev_to_ebitda = Column(Float, nullable=True)
    fcf_yield = Column(Float, nullable=True)
    earnings_yield = Column(Float, nullable=True)

    momentum_12m = Column(Float, nullable=True)
    momentum_6m = Column(Float, nullable=True)
    momentum_3m = Column(Float, nullable=True)
    relative_strength = Column(Float, nullable=True)
    above_200dma = Column(Float, nullable=True)
    volume_trend = Column(Float, nullable=True)

    debt_to_equity = Column(Float, nullable=True)
    current_ratio = Column(Float, nullable=True)
    quick_ratio = Column(Float, nullable=True)
    beta = Column(Float, nullable=True)
    volatility = Column(Float, nullable=True)
    max_drawdown = Column(Float, nullable=True)
    free_cashflow = Column(Float, nullable=True)
    net_debt_to_ebitda = Column(Float, nullable=True)
    held_percent_institutions = Column(Float, nullable=True)
    recommendation_mean = Column(Float, nullable=True)


class StockHistory(Base):
    __tablename__ = "stock_history"

    id = Column(Integer, primary_key=True, autoincrement=True)
    ticker = Column(String, nullable=False, index=True)
    score_date = Column(DateTime, default=datetime.utcnow, nullable=False)
    adjusted_score = Column(Float, nullable=True)
    quality_score = Column(Float, nullable=True)
    growth_score = Column(Float, nullable=True)
    valuation_score = Column(Float, nullable=True)
    momentum_score = Column(Float, nullable=True)
    safety_score = Column(Float, nullable=True)
    rating = Column(String, nullable=True)
    final_pick = Column(Boolean, default=False)
    hard_reject = Column(Boolean, default=False)


class Watchlist(Base):
    __tablename__ = "watchlist"

    id = Column(Integer, primary_key=True, autoincrement=True)
    ticker = Column(String, nullable=False, index=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    user_id = Column(String, nullable=True)
