from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.router import api_router
from app.core.config import settings
from app.core.site import mount_site

app = FastAPI(title="MonsoonCover API", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(api_router)


@app.get("/health")
def health() -> dict:
    return {"status": "ok", "environment": settings.environment}


# Last, because it answers every address the API does not.
if settings.frontend_dist:
    mount_site(app, settings.frontend_dist)
