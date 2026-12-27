from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.routes.account import router as account_router
from app.api.routes.birth_profiles import router as birth_profiles_router
from app.api.routes.predictions import router as predictions_router
from app.api.routes.readings import router as readings_router
from app.api.routes.vedic_profiles import router as vedic_profiles_router

app = FastAPI(title="Astro API", description="Consumer astrology platform API", version="0.1.0", openapi_url="/api/v1/openapi.json", docs_url="/api/v1/docs")
app.add_middleware(CORSMiddleware, allow_origins=["http://localhost:3000"], allow_credentials=True, allow_methods=["GET", "POST", "PATCH", "DELETE", "OPTIONS"], allow_headers=["Authorization", "Content-Type", "Idempotency-Key"])
app.include_router(account_router, prefix="/api/v1")
app.include_router(birth_profiles_router, prefix="/api/v1")
app.include_router(predictions_router, prefix="/api/v1")
app.include_router(readings_router, prefix="/api/v1")
app.include_router(vedic_profiles_router, prefix="/api/v1")

@app.get("/health", tags=["operations"])
async def health() -> dict[str, str]:
    return {"status": "ok", "service": "astro-api"}

@app.get("/api/v1", tags=["meta"])
async def api_root() -> dict[str, str]:
    return {"name": "Astro API", "version": "v1", "status": "foundation"}
