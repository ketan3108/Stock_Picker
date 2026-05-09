from typing import Dict, List, Optional, Tuple
import logging
from .realtime_service import RealTimeDataService

logger = logging.getLogger(__name__)


class AIValidationService:
    """AI-powered validation service for stock picks"""

    @staticmethod
    def validate_stock_pick(fundamentals: Dict, ticker: str) -> Dict:
        """
        Validate a stock pick by cross-checking fundamentals with real-time data
        Returns validation score and reasoning
        """
        validation_result = {
            "overall_score": 0,
            "confidence_level": "LOW",
            "checks_passed": 0,
            "total_checks": 0,
            "issues": [],
            "strengths": [],
            "recommendation": "HOLD"
        }

        # Get real-time data
        realtime_data = RealTimeDataService.get_current_price(ticker)
        technicals = RealTimeDataService.get_technical_indicators(ticker)
        news_sentiment = RealTimeDataService.get_news_sentiment(ticker)

        if not realtime_data:
            validation_result["issues"].append("Unable to fetch real-time price data")
            return validation_result

        # Check 1: Price vs Fundamentals alignment
        pe_ratio = fundamentals.get('pe_ratio')
        if pe_ratio and pe_ratio > 0:
            validation_result["total_checks"] += 1
            # Low P/E (< 15) is generally good for value investing
            if pe_ratio < 15:
                validation_result["checks_passed"] += 1
                validation_result["strengths"].append(f"Attractive P/E ratio of {pe_ratio}")
            elif pe_ratio > 30:
                validation_result["issues"].append(f"High P/E ratio of {pe_ratio} may indicate overvaluation")

        # Check 2: Debt levels
        total_debt_to_equity = fundamentals.get('total_debt_to_equity')
        if total_debt_to_equity is not None:
            validation_result["total_checks"] += 1
            if total_debt_to_equity < 0.5:
                validation_result["checks_passed"] += 1
                validation_result["strengths"].append(f"Conservative debt levels ({total_debt_to_equity})")
            elif total_debt_to_equity > 2.0:
                validation_result["issues"].append(f"High debt levels ({total_debt_to_equity}) increase risk")

        # Check 3: Profitability
        roic = fundamentals.get('roic')
        if roic is not None:
            validation_result["total_checks"] += 1
            if roic > 0.10:  # 10% ROIC threshold
                validation_result["checks_passed"] += 1
                validation_result["strengths"].append(f"Strong ROIC of {roic:.1%}")
            elif roic < 0:
                validation_result["issues"].append(f"Negative ROIC ({roic:.1%}) indicates poor capital efficiency")

        # Check 4: Growth
        revenue_growth_3y = fundamentals.get('revenue_growth_3y')
        if revenue_growth_3y is not None:
            validation_result["total_checks"] += 1
            if revenue_growth_3y > 0.05:  # 5% annual growth
                validation_result["checks_passed"] += 1
                validation_result["strengths"].append(f"Solid revenue growth ({revenue_growth_3y:.1%} over 3 years)")
            elif revenue_growth_3y < -0.05:
                validation_result["issues"].append(f"Declining revenue ({revenue_growth_3y:.1%} over 3 years)")

        # Check 5: Liquidity
        current_ratio = fundamentals.get('current_ratio')
        if current_ratio is not None:
            validation_result["total_checks"] += 1
            if current_ratio > 1.5:
                validation_result["checks_passed"] += 1
                validation_result["strengths"].append(f"Good liquidity (current ratio: {current_ratio})")
            elif current_ratio < 1.0:
                validation_result["issues"].append(f"Poor liquidity (current ratio: {current_ratio})")

        # Check 6: Technical Analysis
        if technicals:
            validation_result["total_checks"] += 1
            rsi = technicals.get('rsi')
            if rsi:
                if rsi < 30:
                    validation_result["strengths"].append(f"Oversold condition (RSI: {rsi})")
                    validation_result["checks_passed"] += 0.5  # Partial credit
                elif rsi > 70:
                    validation_result["issues"].append(f"Overbought condition (RSI: {rsi})")

            # Trend alignment
            above_sma_20 = technicals.get('above_sma_20')
            above_sma_50 = technicals.get('above_sma_50')
            if above_sma_20 and above_sma_50:
                validation_result["checks_passed"] += 0.5
                validation_result["strengths"].append("Price above key moving averages")
            elif not above_sma_20 and not above_sma_50:
                validation_result["issues"].append("Price below key moving averages")

        # Check 7: News Sentiment
        if news_sentiment:
            validation_result["total_checks"] += 1
            sentiment = news_sentiment.get('sentiment_score', 0)
            if sentiment > 2:
                validation_result["checks_passed"] += 1
                validation_result["strengths"].append("Positive recent news sentiment")
            elif sentiment < -2:
                validation_result["issues"].append("Negative recent news sentiment")

        # Calculate overall score
        if validation_result["total_checks"] > 0:
            raw_score = (validation_result["checks_passed"] / validation_result["total_checks"]) * 100
            validation_result["overall_score"] = round(raw_score, 1)

            # Determine confidence level
            if raw_score >= 80:
                validation_result["confidence_level"] = "HIGH"
                validation_result["recommendation"] = "BUY"
            elif raw_score >= 60:
                validation_result["confidence_level"] = "MEDIUM"
                validation_result["recommendation"] = "BUY"
            elif raw_score >= 40:
                validation_result["confidence_level"] = "LOW"
                validation_result["recommendation"] = "HOLD"
            else:
                validation_result["confidence_level"] = "LOW"
                validation_result["recommendation"] = "AVOID"

        return validation_result

    @staticmethod
    def get_sector_comparison(ticker: str, sector: str, fundamentals: Dict) -> Dict:
        """Compare stock performance against sector peers"""
        # This would require sector peer data - simplified version
        sector_performance = RealTimeDataService.get_sector_performance()

        comparison = {
            "sector_performance": sector_performance.get(sector, 0) if sector_performance else 0,
            "stock_vs_sector": "NEUTRAL",
            "sector_rank": "UNKNOWN"
        }

        # Simple sector comparison based on fundamentals
        pe_ratio = fundamentals.get('pe_ratio')
        if pe_ratio and sector_performance:
            sector_avg_pe = {
                "Technology": 25,
                "Healthcare": 20,
                "Financial": 15,
                "Energy": 12,
                "Consumer": 18
            }.get(sector, 20)

            if pe_ratio < sector_avg_pe * 0.8:
                comparison["stock_vs_sector"] = "ATTRACTIVE"
            elif pe_ratio > sector_avg_pe * 1.2:
                comparison["stock_vs_sector"] = "EXPENSIVE"

        return comparison

    @staticmethod
    def generate_investment_thesis(fundamentals: Dict, validation: Dict, ticker: str) -> str:
        """Generate a concise investment thesis based on analysis"""
        thesis_parts = []

        # Fundamentals summary
        pe = fundamentals.get('pe_ratio')
        roic = fundamentals.get('roic')
        growth = fundamentals.get('revenue_growth_3y')
        debt = fundamentals.get('total_debt_to_equity')

        if pe and pe < 15:
            thesis_parts.append(f"trading at attractive {pe} P/E")
        if roic and roic > 0.10:
            thesis_parts.append(f"with strong {roic:.1%} ROIC")
        if growth and growth > 0.05:
            thesis_parts.append(f"showing {growth:.1%} revenue growth")
        if debt and debt < 0.5:
            thesis_parts.append("conservative balance sheet")

        # Validation insights
        score = validation.get('overall_score', 0)
        if score >= 80:
            thesis_parts.append("high confidence pick")
        elif score >= 60:
            thesis_parts.append("reasonable valuation with solid fundamentals")
        else:
            thesis_parts.append("requires careful monitoring")

        thesis = f"{ticker} appears to be {' and '.join(thesis_parts)}."

        if validation.get('issues'):
            thesis += f" Key concerns: {', '.join(validation['issues'][:2])}."

        return thesis