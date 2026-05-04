from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import StreamingResponse
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List

from app.database import get_db
from app.repository.device_repository import DeviceRepository
from app.services.notification_service import NotificationService
from app.schemas.device import (
    DeviceCreate,
    DeviceUpdate,
    DeviceResponse,
    NotificationPayload,
)

router = APIRouter(prefix="/deviceConfigNotification", tags=["Device Config Notification"])


# ── Notification Endpoints ─────────────────────────────────────────────────────

@router.get(
    "/notifications",
    response_model=List[NotificationPayload],
    summary="Get pending config-change notifications (REST)",
    description=(
        "Returns JSON notifications for all devices where config_changed=True. "
        "Does NOT reset the flag. Use /notifications/acknowledge to reset after reading."
    ),
)
async def get_notifications(db: AsyncSession = Depends(get_db)):
    service = NotificationService(db)
    return await service.get_pending_notifications()


@router.post(
    "/notifications/acknowledge",
    response_model=List[NotificationPayload],
    summary="Acknowledge notifications (fetch + reset flag)",
    description=(
        "Returns notifications for all changed devices AND resets "
        "config_changed=False so they won't appear again on next poll."
    ),
)
async def acknowledge_notifications(db: AsyncSession = Depends(get_db)):
    service = NotificationService(db)
    return await service.get_and_reset_notifications()


@router.get(
    "/notifications/stream",
    summary="Real-time config-change stream (SSE)",
    description=(
        "Opens a Server-Sent Events stream. Polls DB every N seconds "
        "and pushes JSON notifications whenever config_changed=True is found. "
        "Connect via: curl -N http://localhost:8000/deviceConfigNotification/notifications/stream"
    ),
    response_class=StreamingResponse,
)
async def stream_notifications(db: AsyncSession = Depends(get_db)):
    service = NotificationService(db)
    return StreamingResponse(
        service.poll_and_notify(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "X-Accel-Buffering": "no",  # Disables nginx buffering for SSE
        },
    )


# ── Device CRUD Endpoints ──────────────────────────────────────────────────────

@router.post(
    "/devices",
    response_model=DeviceResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Register a new device",
)
async def create_device(payload: DeviceCreate, db: AsyncSession = Depends(get_db)):
    repo = DeviceRepository(db)
    return await repo.create(payload)


@router.get(
    "/devices",
    response_model=List[DeviceResponse],
    summary="List all devices",
)
async def list_devices(db: AsyncSession = Depends(get_db)):
    repo = DeviceRepository(db)
    return await repo.get_all()


@router.get(
    "/devices/{device_id}",
    response_model=DeviceResponse,
    summary="Get device by ID",
)
async def get_device(device_id: int, db: AsyncSession = Depends(get_db)):
    repo = DeviceRepository(db)
    device = await repo.get_by_id(device_id)
    if not device:
        raise HTTPException(status_code=404, detail=f"Device {device_id} not found")
    return device


@router.patch(
    "/devices/{device_id}",
    response_model=DeviceResponse,
    summary="Update device fields (simulates batch job setting config_changed=True)",
)
async def update_device(
    device_id: int, payload: DeviceUpdate, db: AsyncSession = Depends(get_db)
):
    repo = DeviceRepository(db)
    device = await repo.update(device_id, payload)
    if not device:
        raise HTTPException(status_code=404, detail=f"Device {device_id} not found")
    return device


@router.delete(
    "/devices/{device_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete a device",
)
async def delete_device(device_id: int, db: AsyncSession = Depends(get_db)):
    repo = DeviceRepository(db)
    deleted = await repo.delete(device_id)
    if not deleted:
        raise HTTPException(status_code=404, detail=f"Device {device_id} not found")
