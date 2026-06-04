from fastapi import APIRouter
from ..database import get_db
router = APIRouter(tags=["health"])

@router.get("/health")
def health_check():
    return {"status": "ok", "version": "1.0.0"}