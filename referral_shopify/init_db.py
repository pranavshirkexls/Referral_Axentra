import asyncio
from sqlalchemy.future import select
from src.app.database import engine, Base, AsyncSessionLocal
from src.modules.V1 import models
from src.modules.V1.models import ReferralProgram

async def init_models():
    async with engine.begin() as conn:
        # Be careful with drop_all in production!
        # For now, it resets the DB schema to include new tables.
        await conn.run_sync(Base.metadata.drop_all)
        await conn.run_sync(Base.metadata.create_all)
    print("Tables created successfully!")

    # Seed Default Programs
    async with AsyncSessionLocal() as session:
        # Check if programs exist
        result = await session.execute(select(ReferralProgram))
        programs = result.scalars().all()
        
        if not programs:
            print("Seeding default referral programs...")
            standard_program = ReferralProgram(
                name="Standard Referral Program",
                program_type="standard",
                is_active=True,
                referrer_reward_type="percentage",
                referrer_reward_value="10",
                referee_reward_type="percentage",
                referee_reward_value="5",
                minimum_purchase=50.0,
                expiration_days=30,
                tracking_methods=["email", "url", "code"],
                reward_trigger="order_placed"
            )
            
            holiday_program = ReferralProgram(
                name="Holiday Special",
                program_type="holiday",
                is_active=False,
                referrer_reward_type="percentage",
                referrer_reward_value="20",
                referee_reward_type="percentage",
                referee_reward_value="15",
                minimum_purchase=100.0,
                expiration_days=14,
                tracking_methods=["email", "url", "code"],
                reward_trigger="order_placed"
            )
            
            session.add(standard_program)
            session.add(holiday_program)
            await session.commit()
            print("Default programs seeded.")
        else:
            print("Referral programs already exist.")

if __name__ == "__main__":
    asyncio.run(init_models())
