# from fastapi import APIRouter, Body, HTTPException, Response, Depends
# from typing import Optional, List
# from sqlalchemy.ext.asyncio import AsyncSession

# from .services import ReferralService
# from .schemas import (
#     ReferralRequest,
#     ReferralResponse,
#     ShopifyDetailsRequest,
#     ShopifyDetailsResponse
# )
# from .dao import ShopifyDAO
# from referral_shopify.src.app.database import get_db
# from referral_shopify.src.app.auth import verify_jwt_token

# router = APIRouter()
# dao = ShopifyDAO()



# @router.post("/get_referral_link", response_model=ReferralResponse)
# def get_referral_link(
#     data: Optional[ReferralRequest] = Body(None),
#     auth_data=Depends(verify_jwt_token),
# ):
#     if not data:
#         raise HTTPException(400, "Request body is missing")

#     if not data.shop or data.customer_id is None:
#         raise HTTPException(400, "Missing: shop or customer_id")

#     return ReferralService.generate_referral_link(data)


# @router.post("/", response_model=ShopifyDetailsResponse)
# async def create_shopify(
#     shopify: ShopifyDetailsRequest,
#     db: AsyncSession = Depends(get_db)
# ):
#     return await dao.create_shopify(db, shopify)


# @router.get("/", response_model=List[ShopifyDetailsResponse])
# async def get_all_shopify(db: AsyncSession = Depends(get_db)):
#     return await dao.get_all_shopify(db)


# @router.get("/{id}", response_model=ShopifyDetailsResponse)
# async def get_shopify(id: int, db: AsyncSession = Depends(get_db)):
#     record = await dao.get_shopify(db, id)
#     if not record:
#         raise HTTPException(404, "Shopify detail not found")
#     return record


# @router.put("/{id}", response_model=ShopifyDetailsResponse)
# async def update_shopify(
#     id: int,
#     shopify: ShopifyDetailsRequest,
#     db: AsyncSession = Depends(get_db),
# ):
#     updated = await dao.update_shopify(db, id, shopify)
#     if not updated:
#         raise HTTPException(404, "Shopify detail not found")
#     return updated


# @router.delete("/{id}", response_model=dict)
# async def delete_shopify(id: int, db: AsyncSession = Depends(get_db)):
#     deleted = await dao.delete_shopify(db, id)
#     if not deleted:
#         raise HTTPException(404, "Shopify detail not found")
#     return {"detail": "Deleted successfully"}
