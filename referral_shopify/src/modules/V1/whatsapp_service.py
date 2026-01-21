import os
import httpx
import logging

logger = logging.getLogger(__name__)

XIRCLS_API_KEY = os.getenv("XIRCLS_WHATSAPP_API_KEY")
XIRCLS_WHATSAPP_URL = os.getenv("XIRCLS_WHATSAPP_URL")
ENABLE_WHATSAPP = os.getenv("ENABLE_WHATSAPP", "false").lower() == "true"


async def send_whatsapp_message(
    phone: str,
    message: str,
):
    """
    Sends WhatsApp message via XIRCLS.
    Safe to call even when disabled.
    """

    if not ENABLE_WHATSAPP:
        logger.info("WhatsApp disabled — skipping send")
        return {"status": "disabled"}

    if not XIRCLS_API_KEY:
        logger.error("XIRCLS API key missing")
        return {"status": "error", "reason": "missing_api_key"}

    payload = {
        "phone": phone,
        "message": message
    }

    headers = {
        "Authorization": f"Bearer {XIRCLS_API_KEY}",
        "Content-Type": "application/json"
    }

    try:
        async with httpx.AsyncClient(timeout=10) as client:
            response = await client.post(
                XIRCLS_WHATSAPP_URL,
                json=payload,
                headers=headers
            )

        if response.status_code != 200:
            logger.error(f" WhatsApp failed: {response.text}")
            return {"status": "failed", "response": response.text}

        logger.info("WhatsApp sent successfully")
        return response.json()

    except Exception as e:
        logger.exception(" WhatsApp exception")
        return {"status": "exception", "error": str(e)}
