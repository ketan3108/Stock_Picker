from app.db.database import SessionLocal
from app.services.scoring_service import load_csv_to_db, run_scoring_engine


def run_daily_refresh() -> None:
    with SessionLocal() as db:
        output = run_scoring_engine()
        print(output.get("stdout", ""))
        print(output.get("stderr", ""))
        load_csv_to_db(db)


if __name__ == "__main__":
    run_daily_refresh()
