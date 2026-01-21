from typing import Any, Dict
from datetime import datetime


def format_response(success: bool, message: str, data: Any = None) -> Dict:
    """Standard API response format"""
    return {
        "success": success,
        "message": message,
        "data": data,
        "timestamp": datetime.utcnow().isoformat()
    }

