from fastapi import APIRouter, Depends, HTTPException, status

from ..dependencies import get_pixoo_controller, get_store
from ..models.device import DeviceConfig

router = APIRouter(prefix="/device", tags=["device"])


@router.get("/")
def read_device_config(store=Depends(get_store)) -> dict:
    ip = store.get_device_ip()
    return {"ip": ip}


@router.put("/", response_model=DeviceConfig)
def update_device_config(payload: DeviceConfig, store=Depends(get_store)):
    controller = get_pixoo_controller()
    try:
        controller.configure(str(payload.ip))
    except Exception as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc
    store.set_device_ip(str(payload.ip))
    return payload
