from fastapi import APIRouter, Depends, Header, HTTPException
from sqlalchemy.orm import Session

from app.config import settings
from app.db.database import get_db
from app.services.scoring_service import refresh_scores

router = APIRouter()


def validate_admin_token(x_admin_token: str = Header(None)) -> None:
    if x_admin_token is None or x_admin_token != settings.ADMIN_TOKEN:
        raise HTTPException(status_code=401, detail="Invalid admin token")


@router.post("", dependencies=[Depends(validate_admin_token)])
def refresh_stock_scores(db: Session = Depends(get_db)) -> dict:
    output = refresh_scores(db)
    return {
        "success": True,
        "message": "Stock scores refreshed and saved to the database.",
        "engine_returncode": output.get("returncode"),
        "stdout": output.get("stdout"),
        "stderr": output.get("stderr"),
    }
