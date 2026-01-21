from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime

from src.app.database import get_db
from src.modules.V1.models import ReferralProgram, Referral
from sqlalchemy import func

router = APIRouter()

# --- Pydantic Models ---
class ProgramCreate(BaseModel):
    name: str
    program_type: str = "standard"
    referrer_reward_type: str = "percentage"
    referrer_reward_value: str = "10"
    referee_reward_type: str = "percentage"
    referee_reward_value: str = "5"
    minimum_purchase: float = 0.0
    expiration_days: int = 30
    tracking_methods: List[str] = ["email", "url"]
    reward_trigger: str = "order_placed"
    is_active: bool = False

class ProgramUpdate(BaseModel):
    name: Optional[str] = None
    program_type: Optional[str] = None
    referrer_reward_type: Optional[str] = None
    referrer_reward_value: Optional[str] = None
    referee_reward_type: Optional[str] = None
    referee_reward_value: Optional[str] = None
    minimum_purchase: Optional[float] = None
    expiration_days: Optional[int] = None
    tracking_methods: Optional[List[str]] = None
    reward_trigger: Optional[str] = None
    is_active: Optional[bool] = None

class ProgramResponse(ProgramCreate):
    id: int
    created_at: datetime 
    referrals: int = 0 
    conversions: int = 0
    revenue: float = 0.0
    conversion_rate: float = 0.0 

    class Config:
        orm_mode = True
        # Handle datetime serialization if needed, but Pydantic v2 usually fine. 
        # For simple str conversion if created_at is datetime:
        json_encoders = {
            # datetime: lambda v: v.isoformat()
        }

# --- Routes ---

from sqlalchemy import func
from src.modules.V1.models import ReferralProgram, Referral

@router.get("/", response_model=List[ProgramResponse])
async def list_programs(db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(ReferralProgram).order_by(ReferralProgram.id))
    programs = result.scalars().all()
    
    # Enrich with referral stats
    enriched_programs = []
    for p in programs:
        # Count referrals for this program
        stmt = select(func.count()).select_from(Referral).where(Referral.program_id == p.id)
        count_res = await db.execute(stmt)
        count = count_res.scalar()
        
        # We need to return a dict or object that matches ProgramResponse
        # ORM objects can be modified if not frozen, or converted to dict.
        p_dict = p.__dict__.copy()
        p_dict['referrals'] = count or 0

        # Conversions (status='paid') and Revenue (sum of amount)
        stmt_conv = select(
            func.count(Referral.id).label("count"),
            func.sum(Referral.amount).label("revenue")
        ).where(Referral.program_id == p.id, Referral.status == 'paid')
        
        conv_res = await db.execute(stmt_conv)
        conv_row = conv_res.one()
        
        total_conv = conv_row.count or 0
        total_rev = conv_row.revenue or 0.0
        
        p_dict['conversions'] = total_conv
        p_dict['revenue'] = total_rev
        
        if count and count > 0:
            p_dict['conversion_rate'] = round((total_conv / count) * 100, 1)
        else:
            p_dict['conversion_rate'] = 0.0

        enriched_programs.append(p_dict)

    return enriched_programs

@router.post("/", response_model=ProgramResponse)
async def create_program(program: ProgramCreate, db: AsyncSession = Depends(get_db)):
    new_program = ReferralProgram(**program.dict())
    
    # If this new program is set to active, optionally deactivate others?
    # For now, let's allow multiple actives or handle it in specific "activate" logic.
    # To keep it simple and safe: just create it.
    
    db.add(new_program)
    await db.commit()
    await db.refresh(new_program)
    return new_program

@router.patch("/{program_id}", response_model=ProgramResponse)
async def update_program(program_id: int, updates: ProgramUpdate, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(ReferralProgram).where(ReferralProgram.id == program_id))
    program = result.scalar_one_or_none()
    
    if not program:
        raise HTTPException(status_code=404, detail="Program not found")
    
    update_data = updates.dict(exclude_unset=True)
    
    # Logic: If setting is_active=True, deactivate others?
    # This is a common requirement. Let's do it to avoid ambiguity.
    if update_data.get("is_active") is True:
        # Deactivate all others
        stmt = select(ReferralProgram).where(ReferralProgram.id != program_id)
        others_res = await db.execute(stmt)
        others = others_res.scalars().all()
        for p in others:
            p.is_active = False
            
    for key, value in update_data.items():
        setattr(program, key, value)
        
    await db.commit()
    await db.refresh(program)
    return program

@router.delete("/{program_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_program(program_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(ReferralProgram).where(ReferralProgram.id == program_id))
    program = result.scalar_one_or_none()
    
    if not program:
        raise HTTPException(status_code=404, detail="Program not found")
        
    await db.delete(program)
    await db.commit()
    return None
