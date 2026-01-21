from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from src.modules.V1.models import Referrer, Receiver

class ReferralService:

    @staticmethod
    async def should_give_reward(
        db: AsyncSession,
        referrer_code: str,
        order_id: str,
        shop: str
    ) -> bool:
        """
        Validates whether reward should be given.
        """

        stmt = (
            select(Referrer.referrer_code)
            .join(
                Receiver,
                Referrer.referrer_code == Receiver.referrer_code
            )
            .where(
                Referrer.referrer_code == referrer_code,
                Referrer.shop == shop,
                Receiver.order_id == order_id,
                Receiver.reward_given.is_(False),
            )
        )

        result = await db.execute(stmt)
        return result.scalar_one_or_none() is not None


    @staticmethod
    async def mark_reward_given(
        db: AsyncSession,
        referrer_code: str,
        order_id: str
    ):
        # Mark receiver reward
        await db.execute(
            select(Receiver)
            .where(
                Receiver.order_id == order_id,
                Receiver.referrer_code == referrer_code
            )
        )
        receiver = (await db.execute(
            select(Receiver)
            .where(
                Receiver.order_id == order_id,
                Receiver.referrer_code == referrer_code
            )
        )).scalar_one()

        receiver.reward_given = True
        await db.commit()
