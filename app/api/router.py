from fastapi import APIRouter
from app.routes import presigned_url, store_vector, search_vector

router = APIRouter()

router.include_router(store_vector.router, tags=["Store Vector"])

router.include_router(search_vector.router, tags=["Search Vector"])

router.include_router(presigned_url.router, tags=["Presigned URL"])