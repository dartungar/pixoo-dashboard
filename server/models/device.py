from pydantic import BaseModel, IPvAnyAddress


class DeviceConfig(BaseModel):
    ip: IPvAnyAddress
