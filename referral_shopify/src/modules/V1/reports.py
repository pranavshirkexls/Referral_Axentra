from fastapi import APIRouter, Depends, Header, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import text
from src.app.database import get_db 
from .report_utils import get_start_date

router = APIRouter()
# ------------------- auth helper -------------------
def validate_api_key(api_key: str):
    if not api_key:
        raise HTTPException(status_code=401, detail="API key missing")

# ------------------- endpoint -------------------
@router.get("/summary")
async def reports_summary(
    range: str = "30d",
    x_api_key: str = Header(...),
    db: AsyncSession = Depends(get_db)
):
    validate_api_key(x_api_key)
    start_date = get_start_date(range)

    # Total referrers created in range
    total_referrers = (
        await db.execute(
            text("""
                SELECT COUNT(*)
                FROM referrer
                WHERE created_at >= :start_date
            """),
            {"start_date": start_date}
        )
    ).scalar()

    # Total referrals in range
    # total_referrals = (
    #     await db.execute(
    #         text("""
    #             SELECT COUNT(*)
    #             FROM referrals
    #             WHERE created_at >= :start_date
    #         """),
    #         {"start_date": start_date}
    #     )
    # ).scalar()

    # Paid conversions
    total_conversions = (
        await db.execute(
            text("""
                SELECT COUNT(*)
                FROM referrals
                WHERE status = 'paid'
                AND created_at >= :start_date
            """),
            {"start_date": start_date}
        )
    ).scalar()

    # Total revenue
    total_revenue = (
        await db.execute(
            text("""
                SELECT COALESCE(SUM(amount), 0)
                FROM referrals
                WHERE status = 'paid'
                AND created_at >= :start_date
            """),
            {"start_date": start_date}
        )
    ).scalar()

    conversion_rate = (
        round((total_conversions / total_referrers) * 100, 2)
        if total_referrers > 0 else 0.0
    )

    return {
        "range": range,
        "total_referrers": total_referrers,
        # "total_referrals": total_referrals,
        "total_conversions": total_conversions,
        "total_revenue_usd": float(total_revenue),
        "conversion_rate": f"{conversion_rate}%"
    }
@router.get("/referrals")
async def recent_referrals(
    range: str = "30d",
    x_api_key: str = Header(...),
    db: AsyncSession = Depends(get_db)
):
    validate_api_key(x_api_key)
    start_date = get_start_date(range)

    query = text(
        """
        SELECT
            r.referrer_code,
            rf.shop,
            r.referred_email,
            r.order_id,
            r.amount,
            r.created_at
        FROM referrals r
        JOIN referrer rf ON rf.referrer_code = r.referrer_code
        WHERE r.created_at >= :start_date
        ORDER BY r.created_at DESC
        """
    )

    result = await db.execute(query, {"start_date": start_date})
    rows = result.mappings().all()

    return {
        "range": range,
        "count": len(rows),
        "referrals":rows
    }

@router.get("/performance")
async def performance_metrics(
    range: str = "30d",
    x_api_key: str = Header(...),
    db: AsyncSession = Depends(get_db)
):
    validate_api_key(x_api_key)
    start_date = get_start_date(range)

    # Total referrers
    total_referrers = (
        await db.execute(
            text("SELECT COUNT(*) FROM referrer WHERE created_at >= :start_date"),
            {"start_date": start_date}
        )
    ).scalar()

    # Active referrers (at least one paid referral)
    active_referrers = (
        await db.execute(
            text("""
                SELECT COUNT(DISTINCT referrer_code)
                FROM referrals
                WHERE status = 'paid'
                AND created_at >= :start_date
            """),
            {"start_date": start_date}
        )
    ).scalar()

    # Total earnings
    total_earning = (
        await db.execute(
            text("""
                SELECT COALESCE(SUM(amount), 0)
                FROM referrals
                WHERE status = 'paid'
                AND created_at >= :start_date
            """),
            {"start_date": start_date}
        )
    ).scalar()

    # Total conversions
    total_conversions = (
        await db.execute(
            text("""
                SELECT COUNT(*)
                FROM referrals
                WHERE status = 'paid'
                AND created_at >= :start_date
            """),
            {"start_date": start_date}
        )
    ).scalar()

    # Average earning per active referrer
    avg_earning = (
        total_earning / active_referrers
        if active_referrers > 0
        else 0.0
    )

    return {
        "range": range,
        "total_referrers": total_referrers,
        "active_referrers": active_referrers,
        "total_conversions": total_conversions,
        "average_earning": round(float(avg_earning), 2),
        "total_earning": float(total_earning)
    }

@router.get("/conversions")
async def conversions_report(
    range: str = "30d",
    x_api_key: str = Header(...),
    db: AsyncSession = Depends(get_db)
):
    validate_api_key(x_api_key)
    start_date = get_start_date(range)

    query = text("""
        SELECT
            r.order_id,
            r.referred_email          AS customer,
            rf.shop                  AS referrer,
            r.amount                 AS order_value,
            r.status,
            r.created_at             AS date
        FROM referrals r
        JOIN referrer rf ON rf.referrer_code = r.referrer_code
        WHERE r.created_at >= :start_date
        ORDER BY r.created_at DESC
    """)

    result = await db.execute(query, {"start_date": start_date})
    rows = result.mappings().all()

    return {
        "range": range,
        "count": len(rows),
        "conversions": rows
    }


