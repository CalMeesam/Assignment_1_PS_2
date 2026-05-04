from pydantic import BaseModel, Field
from typing import Optional


# ── Request Schemas ────────────────────────────────────────────────────────────

class DeviceCreate(BaseModel):
    """Schema for creating a new device."""
    device_ip: str = Field(..., example="192.168.1.10")
    device_details: Optional[str] = Field(None, example="Router - Floor 2")
    config_changed: bool = Field(default=False)


class DeviceUpdate(BaseModel):
    """Schema for updating device fields (all optional)."""
    device_ip: Optional[str] = None
    device_details: Optional[str] = None
    config_changed: Optional[bool] = None


# ── Response Schemas ───────────────────────────────────────────────────────────

class DeviceResponse(BaseModel):
    """Schema returned to the client for a device record."""
    id: int
    device_ip: str
    device_details: Optional[str]
    config_changed: bool

    model_config = {"from_attributes": True}  # Allows ORM object → Pydantic


class NotificationPayload(BaseModel):
    """
    JSON notification sent to users when config_changed = True.
    This is the core output of the system.
    """
    event: str = Field(default="CONFIG_CHANGED", description="Event type identifier")
    device_id: int
    device_ip: str
    device_details: Optional[str]
    message: str
    config_changed: bool
