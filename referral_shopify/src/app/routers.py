from fastapi import APIRouter, Depends, HTTPException
from src.modules.V1.routers import router as v1_router
from .shopify_auth import router as auth_router
import requests


api_router = APIRouter()

# 1. Shopify Auth Routes
# Main adds "/api", so here we just add "/v1/auth"
# Final URL: /api/v1/auth/install
api_router.include_router(auth_router, prefix="/v1/auth", tags=["Shopify Auth"])

# 2. V1 API Routes (Referrals, etc.)
# Main adds "/api", so here we just add "/v1"
# Final URL: /api/v1/referral/create
api_router.include_router(v1_router, prefix="/v1", tags=["V1"])

