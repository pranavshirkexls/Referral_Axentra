from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy import func
from src.app.database import get_db
from src.modules.V1.models import Referrer, Referral, ReferralProgram, User

router = APIRouter()

@router.get("/stats")
async def get_dashboard_stats(db: AsyncSession = Depends(get_db)):
    """
    Returns aggregate statistics for the admin dashboard.
    """
    # 1. Total Referrers
    # Count all records in Referrer table
    stmt_referrers = select(func.count(Referrer.referrer_code))
    result_referrers = await db.execute(stmt_referrers)
    total_referrers = result_referrers.scalar() or 0

    # 2. Total Conversions (Referrals with status 'paid' or 'approved')
    # Let's count all referrals that are NOT 'pending' or just count all 'paid'?
    # For now, let's count all 'paid'.
    stmt_conversions = select(func.count(Referral.id)).where(Referral.status == 'paid')
    result_conversions = await db.execute(stmt_conversions)
    total_conversions = result_conversions.scalar() or 0

    # 3. Total Revenue
    # Sum of 'amount' column in Referral table
    stmt_revenue = select(func.sum(Referral.amount))
    result_revenue = await db.execute(stmt_revenue)
    total_revenue = result_revenue.scalar() or 0.0

    # 4. Conversion Rate
    # (Total Conversions / Total Referrers) * 100
    if total_referrers > 0:
        conversion_rate = (total_conversions / total_referrers) * 100
    else:
        conversion_rate = 0.0

    # 5. Active Referrers
    # Count of unique referrers who have at least one 'paid' referral
    stmt_active_referrers = select(func.count(func.distinct(Referral.referrer_code))).where(Referral.status == 'paid')
    result_active_referrers = await db.execute(stmt_active_referrers)
    active_referrers = result_active_referrers.scalar() or 0

    return {
        "totalReferrers": total_referrers,
        "activeReferrers": active_referrers,
        "totalConversions": total_conversions,
        "totalRevenue": round(total_revenue, 2),
        "conversionRate": round(conversion_rate, 1)
    }

@router.get("/recent")
async def get_recent_referrals(limit: int = 5, db: AsyncSession = Depends(get_db)):
    """
    Returns the most recent referrals with details.
    """
    # Join Referral with User to get referrer name (if we had name in User, but we only have email/code)
    # Actually, Referral table has 'customer_name' (referee) and 'referrer_code'.
    # We can try to join User on referrer_code to get referrer email.
    
    # We also join ReferralProgram to get program name.
    
    stmt = (
        select(
            Referral.id,
            Referral.referrer_code,
            Referral.referred_email,
            Referral.amount,
            Referral.commission,
            Referral.status,
            Referral.created_at,
            ReferralProgram.name.label("program_name"),
            User.email.label("referrer_email")
        )
        .outerjoin(ReferralProgram, Referral.program_id == ReferralProgram.id)
        .outerjoin(User, Referral.referrer_code == User.referral_code)
        .order_by(Referral.created_at.desc())
        .limit(limit)
    )
    
    result = await db.execute(stmt)
    rows = result.all()
    
    recent_data = []
    for row in rows:
        recent_data.append({
            "id": row.id,
            "referrerName": row.referrer_email.split('@')[0] if row.referrer_email else row.referrer_code, # Fallback to code if no email
            "referrerEmail": row.referrer_email or "Unknown",
            "refereeName": row.referred_email.split('@')[0] if row.referred_email else "Unknown",
            "amount": row.amount,
            "commission": row.commission or 0,
            "status": row.status,
            "date": row.created_at.strftime("%Y-%m-%d"),
            "programType": row.program_name or "Standard" # Default if null
        })
        
    return recent_data

@router.get("/top-referrers")
async def get_top_referrers(limit: int = 5, db: AsyncSession = Depends(get_db)):
    """
    Returns top referrers by successful referrals.
    """
    # Group by referrer_code
    stmt = (
        select(
            Referral.referrer_code,
            func.count(Referral.id).label("referrals"),
            func.sum(Referral.amount).label("revenue"),
            func.sum(Referral.commission).label("commission"),
            User.email
        )
        .join(User, Referral.referrer_code == User.referral_code)
        .where(Referral.status == 'paid')
        .group_by(Referral.referrer_code, User.email)
        .order_by(func.count(Referral.id).desc())
        .limit(limit)
    )
    
    result = await db.execute(stmt)
    rows = result.all()
    
    top_data = []
    for i, row in enumerate(rows):
        top_data.append({
            "name": row.email.split('@')[0] if row.email else row.referrer_code,
            "email": row.email,
            "referrals": row.referrals,
            "revenue": row.revenue or 0,
            "commission": row.commission or 0,
            "tier": "Silver" if row.referrals < 10 else "Gold" # Mock tier logic for now
        })
        
    return top_data
