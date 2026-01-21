from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field
from functools import lru_cache

from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[2]

class SecuritySettings(BaseSettings):
    jwt_secret: str                   = Field(default="", validation_alias="JWT_SECRET")
    jwt_algorithm: str                = Field(default="HS256")
    access_token_expire_minutes: int  = Field(default=60 * 24)
    refresh_token_expire_minutes: int = Field(default=60 * 2400)

class Settings(BaseSettings):
    # --- Database (Must match .env) ---
    DATABASE_URL: str
    DB_HOST: str = "localhost"
    DB_PORT: int = 5432
    DB_NAME: str
    DB_USER: str
    DB_PASSWORD: str

    # --- App Info ---
    APP_NAME: str = "Shopify Referral API"
    DEBUG: bool = True
    ENVIRONMENT: str = "development"

    # --- SHOPIFY CONFIGURATION (Added this!) ---
    # These must exist here for the app to read them from .env
    SHOPIFY_API_KEY: str
    SHOPIFY_API_SECRET: str
    SHOPIFY_APP_URL: str
    SCOPES: str = "write_checkouts,read_checkouts,read_custom_fulfillment_services,write_custom_fulfillment_services,read_customers,write_customers,read_price_rules,write_price_rules,read_discounts,write_discounts,read_discounts_allocator_functions,write_discounts_allocator_functions,read_orders,write_orders"

    # --- Security Group ---
    security: SecuritySettings = Field(default_factory=SecuritySettings)

    # --- Configuration ---
    model_config = SettingsConfigDict(
        env_file=BASE_DIR / ".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )
@lru_cache()
def get_settings() -> Settings:
    return Settings()

settings = get_settings()


