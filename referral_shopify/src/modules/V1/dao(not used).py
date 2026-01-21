from sqlalchemy.future import select
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import HTTPException
from .models import ShopifyDetails


class ShopifyDAO:

    @staticmethod
    async def create_shopify(db: AsyncSession, data):
        new_record = ShopifyDetails(**data.dict())

        db.add(new_record)
        await db.commit()
        await db.refresh(new_record)

        return new_record

    @staticmethod
    async def get_all_shopify(db: AsyncSession):
        result = await db.execute(select(ShopifyDetails))
        return result.scalars().all()

    @staticmethod
    async def get_shopify(db: AsyncSession, shopify_id: int):
        result = await db.execute(
            select(ShopifyDetails).where(ShopifyDetails.id == shopify_id)
        )
        record = result.scalar_one_or_none()

        return record

    @staticmethod
    async def update_shopify(db: AsyncSession, shopify_id: int, data):
        result = await db.execute(
            select(ShopifyDetails).where(ShopifyDetails.id == shopify_id)
        )
        record = result.scalar_one_or_none()

        if not record:
            return None

        for key, value in data.dict().items():
            setattr(record, key, value)

        await db.commit()
        await db.refresh(record)

        return record

    @staticmethod
    async def delete_shopify(db: AsyncSession, shopify_id: int):
        result = await db.execute(
            select(ShopifyDetails).where(ShopifyDetails.id == shopify_id)
        )
        record = result.scalar_one_or_none()

        if not record:
            return None

        await db.delete(record)
        await db.commit()

        return True
