import subprocess
import sys
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional

import numpy as np
import pandas as pd
from sqlalchemy import insert
from sqlalchemy.orm import Session

from app.config import settings
from app.db.schemas import Stock, StockHistory


CSV_COLUMNS = [
    "ticker",
    "company_name",
    "sector",
    "industry",
    "market_cap",
    "quality_score",
    "growth_score",
    "valuation_score",
    "momentum_score",
    "safety_score",
    "raw_score",
    "penalty_score",
    "adjusted_score",
    "rating",
    "final_pick",
    "hard_reject",
    "risk_notes",
    "roic",
    "roe",
    "operating_margin",
    "net_margin",
    "gross_margin",
    "revenue_growth_3y",
    "eps_growth",
    "fcf_growth",
    "pe",
    "forward_pe",
    "ev_to_ebitda",
    "price_to_sales",
    "price_to_book",
    "fcf_yield",
    "earnings_yield",
    "momentum_12m",
    "momentum_6m",
    "momentum_3m",
    "relative_strength",
    "above_200dma",
    "debt_to_equity",
    "interest_coverage",
    "current_ratio",
    "altman_z_proxy",
    "beta",
    "volatility",
    "free_cashflow",
]

HISTORY_COLUMNS = [
    "ticker",
    "score_date",
    "adjusted_score",
    "quality_score",
    "growth_score",
    "valuation_score",
    "momentum_score",
    "safety_score",
    "rating",
    "final_pick",
    "hard_reject",
]


def run_scoring_engine() -> Dict[str, str]:
    engine_script = Path(settings.ENGINE_SCRIPT)
    if not engine_script.exists():
        raise FileNotFoundError(f"Engine script not found at {engine_script}")

    process = subprocess.run(
        [sys.executable, str(engine_script)],
        cwd=str(engine_script.parent),
        capture_output=True,
        text=True,
        timeout=4 * 3600,
    )

    return {
        "returncode": str(process.returncode),
        "stdout": process.stdout,
        "stderr": process.stderr,
    }


def _normalize_value(value):
    if pd.isna(value):
        return None
    if isinstance(value, (np.integer, np.floating)):
        return float(value)
    return value


def load_csv_to_db(db: Session, csv_path: Optional[Path] = None, score_date: Optional[datetime] = None) -> None:
    csv_path = Path(csv_path or settings.RESULT_CSV)
    if not csv_path.exists():
        raise FileNotFoundError(f"Result CSV not found: {csv_path}")

    score_date = score_date or datetime.utcnow()
    df = pd.read_csv(csv_path)

    if df.empty:
        return

    df["score_date"] = score_date

    # Drop existing data to ensure schema consistency
    from sqlalchemy import text
    db.execute(text("DELETE FROM stocks"))
    db.execute(text("DELETE FROM stock_history"))

    stock_dicts: List[Dict] = []
    history_dicts: List[Dict] = []

    for record in df.to_dict(orient="records"):
        entry = {key: _normalize_value(record.get(key)) for key in CSV_COLUMNS}
        entry["score_date"] = score_date
        stock_dicts.append(entry)

        history_record = {key: _normalize_value(record.get(key)) for key in HISTORY_COLUMNS}
        history_record["score_date"] = score_date
        history_dicts.append(history_record)

    if stock_dicts:
        stmt = insert(Stock).prefix_with("OR REPLACE")
        db.execute(stmt, stock_dicts)

    if history_dicts:
        history_objects = [StockHistory(**row) for row in history_dicts]
        db.add_all(history_objects)

    db.commit()


def refresh_scores(db: Session) -> Dict[str, str]:
    output = run_scoring_engine()
    load_csv_to_db(db)
    return output
