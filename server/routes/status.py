from fastapi import APIRouter, Depends

from ..dependencies import get_store

router = APIRouter(tags=["status"])


@router.get("/health")
def health_check(store=Depends(get_store)):
    return {
        "ok": True,
        "deviceConfigured": store.get_device_ip() is not None,
    }
