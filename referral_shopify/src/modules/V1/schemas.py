from pydantic import BaseModel
from typing import List, Any, Optional, Dict
from datetime import datetime

class ReferralRequest(BaseModel):
    shop: str
    customer_id: int

class ReferralResponse(BaseModel):
    referral_code: str
    referral_link: str  



class ShopifyDetailsRequest(BaseModel):
    id:int
    outlet_id: int
    shop: Optional[str] = None
    access_token: Optional[str] = None
    access_code: Optional[str] = None
    webhooks: Dict = {}

    

class ShopifyDetailsResponse(BaseModel):
    id: int| None = None
    outlet_id: int | None = None
    shop: Optional[str]
    access_token: Optional[str]
    access_code: Optional[str]
    webhooks: Dict = {}
    created_at: Optional[datetime]
    updated_at: Optional[datetime]

    
    class Config:
        orm_mode = True  

