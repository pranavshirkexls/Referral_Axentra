from fastapi import APIRouter, Request, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from urllib.parse import urlparse, parse_qs
import json
import logging

# Configure logging
logging.basicConfig(
    filename='logs/webhook_debug.log',
    level=logging.INFO,
    format='%(asctime)s - %(message)s'
)


from src.app.database import get_db
from src.modules.V1.referral_validation import validate_and_reward

#-----------for whatsapp notification------------
from src.modules.V1.whatsapp_service import send_whatsapp_message
from src.modules.V1.whatsapp_template import referral_success_message

router = APIRouter()

@router.post("/orders/paid")
async def handle_order_paid(
    request: Request,
    db: AsyncSession = Depends(get_db)
):
    payload = await request.json()
    logging.info(f"RECEIVED PAYLOAD: {json.dumps(payload, indent=2)}")

    customer = payload.get("customer", {}) or {}
    shipping = payload.get("shipping_address", {}) or {}
    line_items = payload.get("line_items", []) or []
    client = payload.get("client_details", {}) or {}

    customer_name = f"{customer.get('first_name', '')} {customer.get('last_name', '')}".strip()
    customer_location = shipping.get("country")

    product_name = line_items[0].get("title") if line_items else None
    order_value = int(float(payload.get("total_price", 0)))

    device = client.get("user_agent")
    source = "referral"  # later replace using UTM

    landing_site = payload.get("landing_site", "")
    referral_code = None

    if landing_site:
        parsed = urlparse(landing_site)
        referral_code = parse_qs(parsed.query).get("ref", [None])[0]

    order_id = str(payload.get("id"))
    customer_email = payload.get("email")
    
    # Shop might be in payload OR headers
    shop = payload.get("shop")
    if not shop:
        shop = request.headers.get("X-Shopify-Shop-Domain")
    
    print(f"WEBHOOK RECEIVED: {order_id}")
    print(f"Shop: {shop}")

    print(f"Landing Site: {landing_site}")
    print(f"Extracted Ref Code: {referral_code}")
    
    # FALLBACK: Check note_attributes if landing_site failed
    if not referral_code:
        note_attributes = payload.get("note_attributes", [])
        for attr in note_attributes:
            value = attr.get("value", "")
            if value and isinstance(value, str) and value.startswith("REF-"):
                referral_code = value
                print(f"Extracted Ref Code from Note Attributes: {referral_code}")
                break
    
    if not referral_code:
        print("WEBHOOK ERROR: No referral code found in landing_site")
        return {"reward": False, "reason": "No referral code"}

    result = await validate_and_reward(
        db,
        referrer_code=referral_code,
        order_id=order_id,
        shop=shop,
        receiver_id=customer_email or "unknown",
        customer_email=customer_email,
        order_paid=True,
        order_value=order_value
    )
    
    print(f"VALIDATION RESULT: {result}")

    # After validate_and_reward() succeeds
    if result.get("reward") is True:
        try:
            await send_whatsapp_message(
                phone="+918591901774", # this is only for testing purpose
                message=referral_success_message(points=10)
            )
        except Exception as e:
            print("WhatsApp failed:", str(e))

    return result
