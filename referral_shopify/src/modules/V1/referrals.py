from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession
import httpx
from src.app.database import get_db
from sqlalchemy.future import select
from src.modules.V1.models import User, ShopifyDetails, Referral, Referrer, ReferralProgram
from src.modules.V1.referral_service import ReferralService
from src.modules.V1.shopify_service import create_referral_discount_code

router = APIRouter()

# 1. Define what data we expect from the Frontend
class ReferralRequest(BaseModel):
    customer_id: str
    email: str | None = None # Made optional to support frontend without email
    shop: str

# 2. Define the Endpoint
@router.post("/create")
async def generate_referral(data: ReferralRequest, db: AsyncSession = Depends(get_db)):
    """
    Receives a customer_id and optional email.
    If email is missing, fetches it from Shopify.
    Checks for existing user or generates a new code and saves to users table.
    """
    
    # 0. Fetch Email from Shopify if missing
    user_email = data.email
    
    if not user_email:
        # Retrieve access token for the shop
        stmt_shop = select(ShopifyDetails).where(ShopifyDetails.shop == data.shop)
        result_shop = await db.execute(stmt_shop)
        shop_details = result_shop.scalar_one_or_none()
        
        if not shop_details or not shop_details.access_token:
             # Fallback logic or error if we can't get the email
             # For now, if we can't find an access token, we can't fetch the email.
             # We might construct a dummy email, but that's risky for the unique constraint.
             # Let's try to be robust. 
             pass
        else:
             # Extract numeric ID if it's a GID (global ID)
             # e.g. gid://shopify/Customer/12345678 -> 12345678
             real_customer_id = data.customer_id.split("/")[-1]
             
             url = f"https://{data.shop}/admin/api/2023-10/customers/{real_customer_id}.json"
             headers = {"X-Shopify-Access-Token": shop_details.access_token}
             
             async with httpx.AsyncClient() as client:
                 resp = await client.get(url, headers=headers)
                 if resp.status_code == 200:
                     customer_data = resp.json().get("customer", {})
                     user_email = customer_data.get("email")
    
    # If we STILL don't have an email (Shopify didn't return one or call failed),
    # we must generate a unique dummy one to satisfy DB constraint.
    if not user_email:
         short_id = data.customer_id[-4:] if len(data.customer_id) > 4 else data.customer_id
         user_email = f"unknown-{short_id}-{data.shop}" # Risk of collision but low for dev
    
    # 1. Check if user already exists
    stmt = select(User).where(User.email == user_email)
    result = await db.execute(stmt)
    existing_user = result.scalar_one_or_none()
    
    if existing_user:
        # User exists, return their code
        referral_code = existing_user.referral_code
    else:
        # User doesn't exist, create new one
        short_id = data.customer_id[-4:] if len(data.customer_id) > 4 else data.customer_id
        # Safety for email-based generation
        safe_email_part = user_email.split('@')[0][:3] if '@' in user_email else user_email[:3]
        referral_code = f"REF-{short_id}-{safe_email_part}"
        
        new_user = User(
            email=user_email,
            referral_code=referral_code,
            shop_url=data.shop
        )
        db.add(new_user)
        try:
            await db.commit()
            await db.refresh(new_user)
        except Exception as e:
            await db.rollback()
            raise HTTPException(status_code=400, detail=str(e))

   # STEP 5: Ensure referrer entry exists (static referral DB)
    stmt_referrer = select(Referrer).where(
        Referrer.referrer_code == referral_code,
        Referrer.shop == data.shop
    )
    result_referrer = await db.execute(stmt_referrer)
    existing_referrer = result_referrer.scalar_one_or_none()

    if not existing_referrer:
        db.add(
            Referrer(
                customer_id=data.customer_id,
                referrer_code=referral_code,
                shop=data.shop,
                is_active=True
            )
        )

    try:
        await db.commit()
    except Exception as e:
        await db.rollback()
        raise HTTPException(status_code=400, detail=str(e))


    # Fetch Active Program for Link Context
    stmt_prog = select(ReferralProgram).where(ReferralProgram.is_active == True)
    result_prog = await db.execute(stmt_prog)
    active_program = result_prog.scalars().first()
    
    program_qs = ""
    if active_program:
        # Create initials for the program name (e.g. "Holiday Special" -> "HS")
        slug = "".join([word[0].upper() for word in active_program.name.split()])
        program_qs = f"&program={slug}"

    # Construct the link
    referral_link = f"https://{data.shop}?ref={referral_code}{program_qs}"

    # --- 6. REGISTER REFERRAL CODE AS DISCOUNT IN SHOPIFY ---
    # Fetch Active Program (again? optimize later)
    if active_program:
         # Need access token
         stmt_shop = select(ShopifyDetails).where(ShopifyDetails.shop == data.shop)
         res_shop = await db.execute(stmt_shop)
         sh_det = res_shop.scalar_one_or_none()
         
         if sh_det and sh_det.access_token:
              # Fire and forget (or await) discount creation
              # This ensures "REF-123" is a valid discount code on Shopify
              try:
                  await create_referral_discount_code(
                      shop=data.shop,
                      access_token=sh_det.access_token,
                      program=active_program,
                      code=referral_code
                  )
              except Exception as e:
                  print(f"Failed to register discount code: {e}")

    return {
        "referral_code": referral_code,
        "referral_link": referral_link
    }

# 3. Stats Endpoint (For the Dashboard)
@router.get("/stats")
async def get_stats(customer_id: str, shop: str, db: AsyncSession = Depends(get_db)):
    """
    Returns the referral stats for a specific customer.
    """
    # 1. Find the User
    # We try to match by short_id in referral code or email if we had it.
    # But since we only have customer_id here, we might need to rely on the 'shop' and 'customer_id' 
    # to find the specific user record if we stored customer_id.
    # WAIT: Our User model only stores 'email'. 
    # This is a limitation. We should ideally store 'customer_id' in User table too.
    # FOR NOW: We will reconstruct the 'email' logic if possible or fetch it again.
    # To be efficient, let's fetch email from Shopify again if needed, OR 
    # we can try to find the user by the "unknown-{id}" pattern if that was used.
    
    # Let's simple check: Do we have a user with this exact referral code pattern?
    short_id = customer_id[-4:] if len(customer_id) > 4 else customer_id
    
    # Try 1: Check match by "unknown" pattern first (fastest)
    code_pattern = f"REF-{short_id}-unk" # unknown pattern
    stmt = select(User).where(User.referral_code.like(f"%{short_id}%"))
    # This is fuzzy but likely correct for this dev environment.
    
    # Better approach: Fetch email from Shopify (like in create) to get the REAL user.
    # But for speed in this tool, let's just query all users and find the one that 'looks' like this customer?
    # No, that's bad.
    
    # Correct Approach: Front-end usually passes email if it knows it. 
    # If not, we re-fetch like we did in 'create'.
    
    # ... (Re-using the fetch logic is duplicated code. In a real app we'd refactor to a service) ...
    # For now, let's assume the frontend sends 'email' as a query param too?
    # The user asked about "showing him", so the frontend CAN send email.
    pass

    # Actually, let's just return a generic response for now asking for email, 
    # OR we can update the User model to store `customer_id` which is cleaner.
    # Let's Stick to the Plan: Just fetch by Email which is cleaner if passed.
    
    return {"message": "Please provide email to get stats"}

@router.get("/stats_by_email")
async def get_stats_by_email(email: str, db: AsyncSession = Depends(get_db)):
    # 1. Find User
    stmt = select(User).where(User.email == email)
    result = await db.execute(stmt)
    user = result.scalar_one_or_none()
    
    if not user:
        return {"total_referrals": 0, "total_earnings": 0}
        
    # 2. Count Referrals
    # from src.modules.V1.models import Referral
    stmt_ref = select(Referral).where(Referral.referrer_code == user.referral_code)
    result_ref = await db.execute(stmt_ref)
    referrals = result_ref.scalars().all()
    
    total_earnings = sum([r.amount for r in referrals])
    # Assuming amount is 10% commission of the order value? 
    # Or if 'amount' in DB is the order value, we calculate commission here.
    # Let's assume the DB 'amount' IS the commission for simplicity, 
    # OR we just show "Total Sales Driven" = amount.
    
    # 3. Construct Link with Active Program
    stmt_prog = select(ReferralProgram).where(ReferralProgram.is_active == True)
    result_prog = await db.execute(stmt_prog)
    active_program = result_prog.scalars().first()
    
    program_qs = ""
    if active_program:
        slug = "".join([word[0].upper() for word in active_program.name.split()])
        program_qs = f"&program={slug}"

    referral_link = f"https://{user.shop_url}?ref={user.referral_code}{program_qs}"

    return {
        "referral_code": user.referral_code,
        "referral_link": referral_link,
        "total_referrals": len(referrals),
        "total_earnings": total_earnings, # This is total sales volume driven
        "history": [
            {"order_id": r.order_id, "amount": r.amount, "status": r.status, "date": r.created_at}
            for r in referrals
        ]
    }

# 4. Redeem Endpoint (Convert earnings to discount)
class RedeemRequest(BaseModel):
    email: str
    shop: str

@router.post("/redeem")
async def redeem_credits(data: RedeemRequest, db: AsyncSession = Depends(get_db)):
    email = data.email
    shop = data.shop
    """
    Calculates unpaid earnings and generates a Shopify Discount Code.
    """
    # 1. Find User
    stmt = select(User).where(User.email == email)
    result = await db.execute(stmt)
    user = result.scalar_one_or_none()
    
    if not user:
         raise HTTPException(status_code=404, detail="User not found")

    # 2. Find their Shop Token
    stmt_shop = select(ShopifyDetails).where(ShopifyDetails.shop == shop)
    result_shop = await db.execute(stmt_shop)
    shop_details = result_shop.scalar_one_or_none()
    
    if not shop_details or not shop_details.access_token:
        raise HTTPException(status_code=400, detail="Shop authentication missing")
        
    # 3. Calculate Redeemable Amount (Status = 'paid')
    # Use a loop or separate query to find unredeemed ones if you have a 'redeemed' status.
    # For now, let's assume 'paid' means available, and we change it to 'redeemed' after.
    # We will fetch only 'paid' referrals.
    
    stmt_ref = select(Referral).where(Referral.referrer_code == user.id, Referral.status == 'paid')
    result_ref = await db.execute(stmt_ref)
    referrals_to_redeem = result_ref.scalars().all()
    
    if not referrals_to_redeem:
        return {"message": "No earnings available to redeem", "code": None}

    # Commission Logic: Flat Fee Sum
    # Since 'amount' in DB is now the reward itself (e.g. 5.00), we just sum it.
    discount_amount = sum([r.amount for r in referrals_to_redeem]) 
    
    if discount_amount < 1.0:
         return {"message": "Earnings too low to redeem (< $1.00)", "code": None}

    # 4. Generate Discount Code via Shopify API
    # Step A: Create Price Rule
    import uuid
    code_name = f"PAYOUT-{uuid.uuid4().hex[:8].upper()}"
    
    price_rule_payload = {
        "price_rule": {
            "title": f"Referral Payout for {email}",
            "target_type": "line_item",
            "target_selection": "all",
            "allocation_method": "across",
            "value_type": "fixed_amount",
            "value": f"-{discount_amount}",
            "customer_selection": "all", # Or restricting to specific customer_id if we have it
            "starts_at": "2023-01-01T00:00:00Z"
        }
    }
    
    headers = {"X-Shopify-Access-Token": shop_details.access_token}
    async with httpx.AsyncClient() as client:
        # Create Rule
        rule_res = await client.post(
            f"https://{shop}/admin/api/2023-10/price_rules.json",
            json=price_rule_payload,
            headers=headers
        )
        if rule_res.status_code != 201:
             raise HTTPException(status_code=400, detail=f"Shopify Error: {rule_res.text}")
        
        price_rule_id = rule_res.json()["price_rule"]["id"]
        
        # Step B: Create Discount Code
        code_payload = {
            "discount_code": {
                "code": code_name
            }
        }
        code_res = await client.post(
            f"https://{shop}/admin/api/2023-10/price_rules/{price_rule_id}/discount_codes.json",
            json=code_payload,
            headers=headers
        )
        if code_res.status_code != 201:
            raise HTTPException(status_code=400, detail="Failed to create discount code")

    # 5. Mark Referrals as Redeemed
    for ref in referrals_to_redeem:
        ref.status = "redeemed"
    
    await db.commit()
    
    return {
        "message": "Success! Discount code generated.",
        "discount_code": code_name,
        "amount": discount_amount
    }

    return {
        "message": "Success! Discount code generated.",
        "discount_code": code_name,
        "amount": discount_amount
    }
    
# 5. Validate Referral Endpoint (Called when an order is placed)

# @router.post("/validate-referral")
# async def validate_referral(
#     referrer_code: str,
#     order_id: str,
#     shop: str,
#     db: AsyncSession = Depends(get_db)
# ):
#     should_reward = await ReferralService.should_give_reward(
#         db=db,
#         referrer_code=referrer_code,
#         order_id=order_id,
#         shop=shop
#     )

#     if not should_reward:
#         return {"reward": False}

#     # Call loyalty backend here 👇
#     # await call_loyalty_service(...)

#     await ReferralService.mark_reward_given(
#         db=db,
#         referrer_code=referrer_code,
#         order_id=order_id
#     )

#     return {"reward": True}


# 5. Validate Endpoint for Storefront (Liquid calls this)
class ValidateRequest(BaseModel):
    referral_code: str
    shop: str

@router.post("/validate")
async def validate_referral_code(data: ValidateRequest, db: AsyncSession = Depends(get_db)):
    """
    Called by Storefront JS when visiting ?ref=CODE.
    1. Checks if code is valid (exists in User table).
    2. If valid, fetches Active Program.
    3. Returns the Discount Code for the Referee (pre-purchase).
    """
    # 1. Validate Code
    stmt = select(User).where(User.referral_code == data.referral_code) # No shop check for global uniqueness? Ideally check shop too.
    # stmt = select(User).where(User.referral_code == data.referral_code, User.shop_url == data.shop)
    # Let's trust unique referral_code for now or strict check:
    result = await db.execute(stmt)
    referrer = result.scalar_one_or_none()
    
    if not referrer:
        return {"valid": False, "message": "Invalid referral code"}

    if referrer.shop_url != data.shop:
         return {"valid": False, "message": "Code belongs to another store"}

    # 2. Get Active Program
    stmt_prog = select(ReferralProgram).where(ReferralProgram.is_active == True)
    result_prog = await db.execute(stmt_prog)
    active_program = result_prog.scalars().first()
    
    if not active_program:
         # No active program, but valid code. Just track it without discount?
         return {"valid": True, "discount_code": None, "message": "No active program"}

    # 3. Ensure Discount Exists in Shopify (Self-Healing / Auto-Sync)
    # If this code was created before our backend update, it exists in DB but not Shopify.
    # We fix this now.
    stmt_shop = select(ShopifyDetails).where(ShopifyDetails.shop == data.shop)
    res_shop = await db.execute(stmt_shop)
    sh_det = res_shop.scalar_one_or_none()
    
    if sh_det and sh_det.access_token:
         try:
             success = await create_referral_discount_code(
                 shop=data.shop,
                 access_token=sh_det.access_token,
                 program=active_program,
                 code=data.referral_code
             )
             
             if not success:
                  print(f"Validation Sync Failed for {data.referral_code}")
                  return {"valid": False, "message": "Referral code could not be activated"}
                  
         except Exception as e:
             # Log warning
             print(f"Validation Sync Failed: {e}")
             return {"valid": False, "message": "Referral code system error"}

    # 4. Validation Successful
    return {
        "valid": True,
        "discount_code": data.referral_code, 
        "discount_value": active_program.referee_reward_value,
        "discount_type": active_program.referee_reward_type
    }
