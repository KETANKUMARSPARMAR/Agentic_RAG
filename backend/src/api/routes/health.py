from fastapi import APIRouter, Depends, Request

from ..dependencies import get_container
from ...infrastructure.container import Container

router = APIRouter(prefix="/health", tags=["health"])


@router.get("")
async def health_check():
    """Basic health check."""
    return {"status": "healthy"}


@router.get("/ready")
async def readiness_check(
    container: Container = Depends(get_container),
):
    """Readiness check including dependencies."""
    checks = {
        "api": "healthy",
        "vector_store": "unknown",
    }

    try:
        info = await container.vector_store.get_collection_info()
        checks["vector_store"] = "healthy" if info.get("status") != "not_found" else "initializing"
    except Exception as e:
        checks["vector_store"] = f"unhealthy: {str(e)}"

    all_healthy = all(v == "healthy" or v == "initializing" for v in checks.values())

    return {
        "status": "ready" if all_healthy else "not_ready",
        "checks": checks,
    }
