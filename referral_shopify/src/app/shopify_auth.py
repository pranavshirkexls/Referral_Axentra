import httpx
from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import RedirectResponse
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from .database import get_db
from .settings import settings
# Import the model we just updated
from src.modules.V1.models import ShopifyDetails 

router = APIRouter()

@router.get("/install")
async def install_app(shop: str):
    """
    Step 1: Redirect user to Shopify Permission Screen
    """
    if not shop:
        raise HTTPException(status_code=400, detail="Missing shop parameter")
    
    install_url = (
        f"https://{shop}/admin/oauth/authorize?"
        f"client_id={settings.SHOPIFY_API_KEY}&"
        f"scope={settings.SCOPES}&"
        f"redirect_uri={settings.SHOPIFY_APP_URL}/api/v1/auth/callback&"
        f"state=random_nonce"
    )
    print(install_url)
    return RedirectResponse(install_url)

@router.get("/callback")
async def callback(shop: str, code: str, db: AsyncSession = Depends(get_db)):
    """
    Step 2: Get the Token and Save it to DB
    """
    if not shop or not code:
        raise HTTPException(status_code=400, detail="Missing parameters")

    # Exchange code for token
    url = f"https://{shop}/admin/oauth/access_token"
    payload = {
        "client_id": settings.SHOPIFY_API_KEY,
        "client_secret": settings.SHOPIFY_API_SECRET,
        "code": code
    }

    async with httpx.AsyncClient() as client:
        response = await client.post(url, json=payload)
    
    # ... (Token exchange code above) ...
    if response.status_code != 200:
        raise HTTPException(status_code=400, detail="Failed to get access token")
        
    data = response.json()
    access_token = data.get("access_token")

    # Save or Update the Shop in Database
    result = await db.execute(select(ShopifyDetails).where(ShopifyDetails.shop == shop))
    existing_shop = result.scalar_one_or_none()

    if existing_shop:
        existing_shop.access_token = access_token
    else:
        new_shop = ShopifyDetails(shop=shop, access_token=access_token)
        db.add(new_shop)
    
    await db.commit()

    # --- AUTO-REGISTER WEBHOOKS ---
    # We want to listen to 'orders/paid' to track referrals
    webhook_url = f"{settings.SHOPIFY_APP_URL}/api/v1/webhooks/orders/paid"
    webhook_payload = {
        "webhook": {
            "topic": "orders/paid",
            "address": webhook_url,
            "format": "json"
        }
    }
    
    async with httpx.AsyncClient() as client:
        # Register Webhook
        # Note: Shopify API version 2023-10
        wh_response = await client.post(
            f"https://{shop}/admin/api/2023-10/webhooks.json",
            json=webhook_payload,
            headers={"X-Shopify-Access-Token": access_token}
        )
        # We don't block login if this fails, but it's good to log it.
        if wh_response.status_code not in [200, 201]:
             print(f"Warning: Webhook registration failed: {wh_response.text}")

    # Success! Redirect them to your App Dashboard inside Shopify
    return RedirectResponse(f"https://{shop}/admin/apps/{settings.SHOPIFY_API_KEY}")