from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update
from typing import List, Optional

from app.models.device import Device
from app.schemas.device import DeviceCreate, DeviceUpdate


class DeviceRepository:
    """
    Handles all database operations for the Device table.
    Keeps DB logic separate from business logic.
    """

    def __init__(self, db: AsyncSession):
        self.db = db

    async def create(self, payload: DeviceCreate) -> Device:
        """Insert a new device record."""
        device = Device(**payload.model_dump())
        self.db.add(device)
        await self.db.commit()
        await self.db.refresh(device)
        return device

    async def get_by_id(self, device_id: int) -> Optional[Device]:
        """Fetch a single device by primary key."""
        result = await self.db.execute(
            select(Device).where(Device.id == device_id)
        )
        return result.scalar_one_or_none()

    async def get_all(self) -> List[Device]:
        """Fetch all devices."""
        result = await self.db.execute(select(Device))
        return result.scalars().all()

    async def get_changed_devices(self) -> List[Device]:
        """
        Core query: fetch all devices where config_changed = True.
        This is polled by the NotificationService.
        """
        result = await self.db.execute(
            select(Device).where(Device.config_changed == True)
        )
        return result.scalars().all()

    async def update(self, device_id: int, payload: DeviceUpdate) -> Optional[Device]:
        """Update device fields; only modifies provided fields."""
        update_data = payload.model_dump(exclude_none=True)
        if not update_data:
            return await self.get_by_id(device_id)

        await self.db.execute(
            update(Device)
            .where(Device.id == device_id)
            .values(**update_data)
        )
        await self.db.commit()
        return await self.get_by_id(device_id)

    async def reset_config_flag(self, device_id: int) -> None:
        """
        After notification is sent, reset config_changed to False
        so the device isn't re-notified on next poll.
        """
        await self.db.execute(
            update(Device)
            .where(Device.id == device_id)
            .values(config_changed=False)
        )
        await self.db.commit()

    async def delete(self, device_id: int) -> bool:
        """Delete a device; returns True if it existed."""
        device = await self.get_by_id(device_id)
        if not device:
            return False
        await self.db.delete(device)
        await self.db.commit()
        return True
