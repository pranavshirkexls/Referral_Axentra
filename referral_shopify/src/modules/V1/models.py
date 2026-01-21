from sqlalchemy import Column, Integer, String, JSON, DateTime, func, Boolean, Float, ForeignKey
from src.app.database import Base
from sqlalchemy import UniqueConstraint


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, autoincrement=True)
    email = Column(String(120), unique=True, nullable=False)
    referral_code = Column(String(50), unique=True, nullable=False)
    shop_url = Column(String(255), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())


# class Referral(Base):
#     __tablename__ = "referrals"
#
#     id = Column(Integer, primary_key=True, autoincrement=True)
#     referrer_code = Column(String(50), nullable=False)
#     order_id = Column(String(100), unique=True, nullable=False)
#     referred_email = Column(String(120))
#     amount = Column(Integer, nullable=False)
#     status = Column(String(20), default="paid")
#     created_at = Column(DateTime(timezone=True), server_default=func.now())
    
class Referral(Base):
    __tablename__ = "referrals"

    id = Column(Integer, primary_key=True, autoincrement=True)
    referrer_code = Column(String(50), nullable=False)
    order_id = Column(String(100), unique=True, nullable=False)
    # Customer
    referred_email = Column(String(120))
    customer_name = Column(String(255), nullable=True)
    customer_location = Column(String(255), nullable=True)
    # Order
    product_name = Column(String(255), nullable=True)
    amount = Column(Integer, nullable=False)          # order value
    commission = Column(Integer, nullable=True)
    # Metadata
    program_id = Column(Integer, ForeignKey('referral_programs.id'), nullable=True) # Linked Program
    source = Column(String(50), nullable=True)         # instagram / email / whatsapp / facebook / twitter / other
    device = Column(String(20), nullable=True)         # mobile / desktop / tablet
    status = Column(String(20), default="paid")
    created_at = Column(DateTime(timezone=True), server_default=func.now())

class ShopifyDetails(Base):
    __tablename__ = "shopify_details"

    id = Column(Integer, primary_key=True, autoincrement=True)
    shop = Column(String(255), unique=True, nullable=False)
    access_token = Column(String(255))
    outlet_id = Column(Integer)
    access_code = Column(String(255))
    webhooks = Column(JSON, default=dict)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

class Receiver(Base):
    __tablename__ = "receiver"

    id = Column(Integer, primary_key=True)
    order_id = Column(String, nullable=False)
    referrer_code = Column(String, nullable=False)

    receiver_email = Column(String, nullable=False)
    shop = Column(String, nullable=False)

    reward_given = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    __table_args__ = (
        UniqueConstraint("order_id", "referrer_code", name="uq_order_referrer"),
    )

class Referrer(Base):
    __tablename__ = "referrer"

    referrer_code = Column(String(50), primary_key=True)
    customer_id = Column(String(100), nullable=False)
    shop = Column(String(255), nullable=False)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

class ReferralProgram(Base):
    __tablename__ = "referral_programs"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(255), nullable=False)
    program_type = Column(String(50), default="standard") # standard, tiered, holiday
    is_active = Column(Boolean, default=True)
    
    # Referrer Rewards
    referrer_reward_type = Column(String(50), default="percentage") # percentage, fixed_amount
    referrer_reward_value = Column(String(50), default="10")
    
    # Referee Rewards
    referee_reward_type = Column(String(50), default="percentage") 
    referee_reward_value = Column(String(50), default="5")
    
    # Rules
    minimum_purchase = Column(Float, default=0.0)
    expiration_days = Column(Integer, default=30)
    
    # Config
    tracking_methods = Column(JSON, default=list) # ["email", "url"]
    reward_trigger = Column(String(50), default="order_placed")
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
