from datetime import datetime, timedelta, timezone

def get_start_date(range: str):
    now = datetime.now(timezone.utc)

    mapping = {
        "7d": 7,
        "30d": 30,
        "90d": 90,
        "1y": 365
    }

    days = mapping.get(range, 30)
    return now - timedelta(days=days)
