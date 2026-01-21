from fastapi import APIRouter
from .reports import router as reports_router   # NEW
# Remove the line importing 'models_router' because models.py usually doesn't have a router
# from src.modules.V1.models import router as models_router 

from src.modules.V1.referrals import router as referral_router
from src.modules.V1.webhooks import router as webhook_router

from src.modules.V1.dashboard import router as dashboard_router
from src.modules.V1.programs import router as programs_router

router = APIRouter()

# Register routers
router.include_router(referral_router, prefix="/referral", tags=["Referrals"])
router.include_router(webhook_router, prefix="/webhooks", tags=["Webhooks"])
router.include_router(reports_router, prefix="/reports", tags=["Reports"])
router.include_router(dashboard_router, prefix="/dashboard", tags=["Dashboard"])
router.include_router(programs_router, prefix="/programs", tags=["Programs"])   # NEW