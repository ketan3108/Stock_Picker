from datetime import datetime
from typing import Optional, List

from pydantic import BaseModel, Field


class StockSummary(BaseModel):
    ticker: str
    company_name: Optional[str]
    sector: Optional[str]
    adjusted_score: Optional[float] = Field(None, description="Overall stock score (0-100)")
    rating: Optional[str] = Field(None, description="Rating category (Buy, Hold, Sell, etc.)")
    final_pick: Optional[bool] = Field(None, description="Whether this is a final pick recommendation")

    class Config:
        from_attributes = True


class StockTopResponse(BaseModel):
    """Enhanced response for /stocks/top with key investment metrics"""
    ticker: str = Field(..., description="Stock ticker symbol")
    company_name: Optional[str] = Field(None, description="Company name")
    sector: Optional[str] = Field(None, description="Business sector")
    industry: Optional[str] = Field(None, description="Industry classification")
    
    # Overall Score & Rating
    adjusted_score: Optional[float] = Field(None, description="Overall AlphaForge score (0-100, higher is better)")
    rating: Optional[str] = Field(None, description="Investment rating (Strong Buy, Buy, Hold, etc.)")
    final_pick: Optional[bool] = Field(None, description="Top pick recommendation")
    
    # Component Scores
    quality_score: Optional[float] = Field(None, description="Financial quality score")
    growth_score: Optional[float] = Field(None, description="Revenue/earnings growth score")
    valuation_score: Optional[float] = Field(None, description="Valuation attractiveness score")
    momentum_score: Optional[float] = Field(None, description="Price momentum score")
    safety_score: Optional[float] = Field(None, description="Financial safety score")
    
    # Key Financial Metrics
    market_cap: Optional[float] = Field(None, description="Market capitalization (USD)")
    pe: Optional[float] = Field(None, description="Price-to-Earnings ratio")
    forward_pe: Optional[float] = Field(None, description="Forward P/E ratio")
    roe: Optional[float] = Field(None, description="Return on Equity (%)")
    roic: Optional[float] = Field(None, description="Return on Invested Capital (%)")
    debt_to_equity: Optional[float] = Field(None, description="Debt-to-Equity ratio")
    current_ratio: Optional[float] = Field(None, description="Current ratio (liquidity)")
    
    # Growth Metrics
    revenue_growth_3y: Optional[float] = Field(None, description="3-year revenue growth (%)")
    eps_growth: Optional[float] = Field(None, description="Earnings per share growth (%)")
    
    # Margins
    operating_margin: Optional[float] = Field(None, description="Operating margin (%)")
    net_margin: Optional[float] = Field(None, description="Net profit margin (%)")
    
    # Price Action
    momentum_12m: Optional[float] = Field(None, description="12-month price momentum (%)")
    above_200dma: Optional[float] = Field(None, description="% above 200-day moving average")
    
    # Risk Metrics
    beta: Optional[float] = Field(None, description="Stock volatility vs market")
    volatility: Optional[float] = Field(None, description="Annual volatility (%)")
    risk_notes: Optional[str] = Field(None, description="Key risk factors")

    class Config:
        from_attributes = True


class StockDetail(StockSummary):
    industry: Optional[str]
    market_cap: Optional[float]
    quality_score: Optional[float]
    growth_score: Optional[float]
    valuation_score: Optional[float]
    momentum_score: Optional[float]
    safety_score: Optional[float]
    raw_score: Optional[float]
    penalty_score: Optional[float]
    risk_notes: Optional[str]
    score_date: Optional[datetime]

    roic: Optional[float]
    roe: Optional[float]
    gross_margin: Optional[float]
    operating_margin: Optional[float]
    net_margin: Optional[float]

    eps_growth: Optional[float]
    fcf_growth: Optional[float]
    revenue_growth_3y: Optional[float]

    pe: Optional[float]
    forward_pe: Optional[float]
    price_to_book: Optional[float]
    price_to_sales: Optional[float]
    ev_to_ebitda: Optional[float]
    fcf_yield: Optional[float]
    earnings_yield: Optional[float]

    momentum_12m: Optional[float]
    momentum_6m: Optional[float]
    momentum_3m: Optional[float]
    relative_strength: Optional[float]
    above_200dma: Optional[float]

    debt_to_equity: Optional[float]
    current_ratio: Optional[float]
    interest_coverage: Optional[float]
    altman_z_proxy: Optional[float]
    beta: Optional[float]
    volatility: Optional[float]
    free_cashflow: Optional[float]

    class Config:
        from_attributes = True


class StockHistoryEntry(BaseModel):
    ticker: str
    score_date: Optional[datetime]
    adjusted_score: Optional[float]
    quality_score: Optional[float]
    growth_score: Optional[float]
    valuation_score: Optional[float]
    momentum_score: Optional[float]
    safety_score: Optional[float]
    rating: Optional[str]
    final_pick: Optional[bool]
    hard_reject: Optional[bool]

    class Config:
        from_attributes = True


class ScreenerRequest(BaseModel):
    min_score: Optional[float] = Field(None, ge=0, le=100)
    min_quality: Optional[float] = Field(None, ge=0, le=100)
    min_safety: Optional[float] = Field(None, ge=0, le=100)
    sector: Optional[str]
    industry: Optional[str]
    above_200dma: Optional[bool]
    final_pick_only: Optional[bool]
    exclude_hard_rejects: Optional[bool]
    max_debt_to_equity: Optional[float]
    min_market_cap: Optional[float]
    limit: Optional[int] = Field(100, ge=1, le=500)


class WatchlistCreate(BaseModel):
    ticker: str


class RealTimeData(BaseModel):
    """Real-time market data for a stock"""
    current_price: Optional[float] = Field(None, description="Current stock price")
    change: Optional[float] = Field(None, description="Price change from previous close")
    change_pct: Optional[float] = Field(None, description="Percentage change")
    volume: Optional[int] = Field(None, description="Trading volume")
    market_cap: Optional[float] = Field(None, description="Market capitalization")
    week_52_high: Optional[float] = Field(None, description="52-week high")
    week_52_low: Optional[float] = Field(None, description="52-week low")
    avg_volume: Optional[int] = Field(None, description="Average volume")
    beta: Optional[float] = Field(None, description="Beta coefficient")


class TechnicalIndicators(BaseModel):
    """Technical analysis indicators"""
    rsi: Optional[float] = Field(None, description="Relative Strength Index (0-100)")
    above_sma_20: Optional[bool] = Field(None, description="Price above 20-day SMA")
    above_sma_50: Optional[bool] = Field(None, description="Price above 50-day SMA")
    above_sma_200: Optional[bool] = Field(None, description="Price above 200-day SMA")
    sma_20: Optional[float] = Field(None, description="20-day Simple Moving Average")
    sma_50: Optional[float] = Field(None, description="50-day Simple Moving Average")
    sma_200: Optional[float] = Field(None, description="200-day Simple Moving Average")


class Headline(BaseModel):
    """Individual news headline"""
    title: Optional[str] = Field(None, description="Headline title")
    url: Optional[str] = Field(None, description="Article URL")
    published: Optional[str] = Field(None, description="Publication date")


class NewsSentiment(BaseModel):
    """News sentiment analysis"""
    sentiment_score: Optional[float] = Field(None, description="Overall sentiment score")
    news_count: Optional[int] = Field(None, description="Number of recent news articles")
    headlines: Optional[List[Headline]] = Field(None, description="Recent news headlines")


class ValidationResult(BaseModel):
    """AI validation results for stock picks"""
    overall_score: Optional[float] = Field(None, description="Validation score (0-100)")
    confidence_level: Optional[str] = Field(None, description="Confidence level (HIGH/MEDIUM/LOW)")
    checks_passed: Optional[float] = Field(None, description="Number of validation checks passed")
    total_checks: Optional[int] = Field(None, description="Total validation checks")
    issues: Optional[list] = Field(None, description="List of validation issues")
    strengths: Optional[list] = Field(None, description="List of validation strengths")
    recommendation: Optional[str] = Field(None, description="Investment recommendation")


class SectorComparison(BaseModel):
    """Sector performance comparison"""
    sector_performance: Optional[float] = Field(None, description="Sector performance (%)")
    stock_vs_sector: Optional[str] = Field(None, description="Stock valuation vs sector")
    sector_rank: Optional[str] = Field(None, description="Stock ranking within sector")


class EnhancedStockDetail(StockDetail):
    """Enhanced stock detail with real-time data and validation"""
    realtime_data: Optional[RealTimeData]
    technical_indicators: Optional[TechnicalIndicators]
    news_sentiment: Optional[NewsSentiment]
    validation: Optional[ValidationResult]
    sector_comparison: Optional[SectorComparison]
    investment_thesis: Optional[str] = Field(None, description="AI-generated investment thesis")

    class Config:
        from_attributes = True


class WatchlistItem(BaseModel):
    id: int
    ticker: str
    created_at: datetime

    class Config:
        from_attributes = True


class WatchlistDetail(BaseModel):
    id: int
    ticker: str
    company_name: Optional[str]
    adjusted_score: Optional[float]
    rating: Optional[str]
    created_at: datetime

    class Config:
        from_attributes = True
