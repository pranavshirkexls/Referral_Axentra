from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .routers import api_router
from fastapi.openapi.utils import get_openapi
from .settings import settings

app = FastAPI(
    title=settings.APP_NAME,
    version="1.0.0"
)

# --- CORS CONFIGURATION ---
# We allow "*" (everything) to stop the 405 errors during development.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], 
    allow_credentials=True,
    allow_methods=["*"], 
    allow_headers=["*"], 
)

# --- ROUTER REGISTRATION ---
# CRITICAL FIX: We added prefix="/api" back. 
# Now your backend responds to: /api/v1/... matches your Frontend URL.
app.include_router(api_router, prefix="/api")


# --- Custom OpenAPI Schema (Keep your existing auth setup) ---
def custom_openapi():
    if app.openapi_schema:
        return app.openapi_schema
    
    openapi_schema = get_openapi(
        title="Referral API",
        version="1.0.0",
        description="API with JWT Auth",
        routes=app.routes,
    )

    if "components" not in openapi_schema:
        openapi_schema["components"] = {}

    if "securitySchemes" not in openapi_schema["components"]:
        openapi_schema["components"]["securitySchemes"] = {}

    openapi_schema["components"]["securitySchemes"]["BearerAuth"] = {
        "type": "http",
        "scheme": "bearer",
        "bearerFormat": "JWT",
    }

    openapi_schema["security"] = [{"BearerAuth": []}]

    app.openapi_schema = openapi_schema
    return app.openapi_schema

app.openapi = custom_openapi

@app.get("/")
async def root():
    return {
        "message": "Welcome to Shopify Referral API",
        "version": "1.0.0",
        "environment": "Development",
        "docs_url": "/docs"
    }