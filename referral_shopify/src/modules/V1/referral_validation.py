from sqlalchemy.future import select
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import HTTPException

from src.modules.V1.models import Referral, Receiver, User, ReferralProgram, ShopifyDetails
from src.modules.V1.referral_reward import credit_loyalty_points
from src.modules.V1.shopify_service import create_discount_code
from src.modules.V1.whatsapp_service import send_whatsapp_message
from src.modules.V1.whatsapp_template import referral_success_message
from sqlalchemy.exc import IntegrityError

async def validate_and_reward(
    db: AsyncSession,
    *,
    referrer_code: str,
    order_id: str,
    shop: str,
    receiver_id: str,
    customer_email: str,
    order_paid: bool,
    order_value: float = 0.0,
):
    if not order_paid:
        return {"reward": False, "reason": "Order not paid"}

    # Ensure referrer exists
    result = await db.execute(
        select(User).where(
            User.referral_code == referrer_code,
            User.shop_url == shop
        )
    )
    referrer = result.scalar_one_or_none()

    if not referrer:
        return {"reward": False, "reason": "Referrer does not exist"}

    # Receiver idempotency
    result = await db.execute(
        select(Receiver).where(
            Receiver.order_id == order_id,
            Receiver.referrer_code == referrer_code
        )
    )
    receiver = result.scalar_one_or_none()

    if not receiver:
        receiver = Receiver(
            receiver_email=customer_email,
            order_id=order_id,
            shop=shop,
            referrer_code=referrer_code,
            reward_given=False
        )
        db.add(receiver)

        try:
            await db.flush()
        except IntegrityError:
            await db.rollback()
            result = await db.execute(
                select(Receiver).where(
                    Receiver.order_id == order_id,
                    Receiver.referrer_code == referrer_code
                )
            )
            receiver = result.scalar_one_or_none()

            if not receiver:
                return {"reward": False, "reason": "Referral creation failed"}

            if receiver.reward_given:
                return {
                    "reward": False,
                    "reason": "Referral already rewarded",
                    "idempotent": True
                }

    # Reward only once
    if receiver.reward_given:
        return {
            "reward": False,
            "reason": "Referral already rewarded",
            "idempotent": True
        }

    # Credit loyalty (Legacy / Optional)
    try:
        await credit_loyalty_points(
            shop=shop,
            email=receiver.receiver_email,
            points=10,
            order_id=order_id,
            referral_code=referrer_code
        )
    except Exception as e:
        # Log error but don't fail the referral creation
        print(f"Loyalty service warning: {str(e)}")

    # --- 13. Create Referral Record (Reward Given) ---
    # Fetch Active Program for Reward Calculation
    stmt_prog = select(ReferralProgram).where(ReferralProgram.is_active == True)
    result_prog = await db.execute(stmt_prog)
    active_program = result_prog.scalars().first()
    
    # REFEREE REWARD LOGIC
    referee_reward_code = None
    if active_program:
        # Fetch Shop Token
        stmt_shop = select(ShopifyDetails).where(ShopifyDetails.shop == shop)
        res_shop = await db.execute(stmt_shop)
        shop_details = res_shop.scalar_one_or_none()
        
        if shop_details and shop_details.access_token:
            try:
                # Determine reward value
                r_type = active_program.referee_reward_type
                r_value = float(active_program.referee_reward_value)
                
                referee_reward_code = await create_discount_code(
                    shop=shop,
                    access_token=shop_details.access_token,
                    code_prefix="WELCOME",
                    reward_type=r_type,
                    reward_value=r_value
                )
                print(f"REFEREE REWARD GENERATED: {referee_reward_code}")
                
                 # Send WhatsApp to Referee (if we have their phone, currently usually email)
                 # Note: The 'customer' object from webhook might have phone.
                 # For now, just logging it. Ideally we email or WhatsApp them.
            except Exception as e:
                print(f"Referee Reward Generation Failed: {e}")
    
    # Default reward if no program found (fallback)
    reward_amount = 5 
    commission_amount = 0

    if active_program:
        try:
           # Calculate Referrer Reward
           if active_program.referrer_reward_type == 'percentage':
               perc = float(active_program.referrer_reward_value)
               reward_amount = order_value * (perc / 100)
           else:
               reward_amount = float(active_program.referrer_reward_value)
        except:
           reward_amount = 5 # fallback

    new_referral = Referral(
        referrer_code=referrer_code,
        order_id=order_id,
        referred_email=customer_email,
        amount=int(reward_amount), # Store as int for now
        status="paid",
        program_id=active_program.id if active_program else None
    )
    db.add(new_referral)

    await db.commit()

    # RETURN RESPONSE (THIS WAS MISSING)
    # RETURN RESPONSE
    return {
        "reward": True,
        "order_id": order_id,
        "referrer_code": referrer_code,
        "referee_reward_code": referee_reward_code
    }
