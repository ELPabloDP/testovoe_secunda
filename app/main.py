from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.dependencies import verify_api_key
from app.api.v1 import organizations, buildings, activities

# TODO: добавить rate limiting для продакшена
# TODO: логирование запросов

app = FastAPI(
    title=settings.app_name,
    description="REST API для справочника организаций, зданий и видов деятельности",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/", tags=["Health"])
async def root():
    """Health check endpoint"""
    return {
        "status": "ok",
        "app": settings.app_name,
        "message": "API is running. Visit /docs for documentation."
    }


# def old_root():
#     return {"message": "Hello World"}  # старая версия


@app.get("/health", tags=["Health"])
async def health_check():
    """Detailed health check"""
    return {"status": "healthy"}


# Include routers with API key protection
app.include_router(
    organizations.router,
    prefix="/api/v1/organizations",
    tags=["Organizations"],
    dependencies=[Depends(verify_api_key)]
)

app.include_router(
    buildings.router,
    prefix="/api/v1/buildings",
    tags=["Buildings"],
    dependencies=[Depends(verify_api_key)]
)

app.include_router(
    activities.router,
    prefix="/api/v1/activities",
    tags=["Activities"],
    dependencies=[Depends(verify_api_key)]
)
