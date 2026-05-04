import asyncio
import json
import logging
from datetime import datetime, timezone
from typing import AsyncGenerator, List

from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.repository.device_repository import DeviceRepository
from app.schemas.device import NotificationPayload

logger = logging.getLogger(__name__)


class NotificationService:
    """
    Core business logic for detecting config changes and building
    JSON notification payloads.

    Two modes:
      1. poll_and_notify()     → used by SSE endpoint (streams in real-time)
      2. get_pending_notifications() → used by REST endpoint (one-time fetch)
    """

    def __init__(self, db: AsyncSession):
        self.repo = DeviceRepository(db)

    def _build_payload(self, device) -> NotificationPayload:
        """Build a structured JSON notification for a single device."""
        return NotificationPayload(
            event="CONFIG_CHANGED",
            device_id=device.id,
            device_ip=device.device_ip,
            device_details=device.device_details,
            message=(
                f"Configuration change detected on device "
                f"{device.device_ip} at "
                f"{datetime.now(timezone.utc).isoformat()}"
            ),
            config_changed=device.config_changed,
        )

    async def get_pending_notifications(self) -> List[NotificationPayload]:
        """
        REST mode: Returns all devices with config_changed=True
        as a list of notification payloads.

        Does NOT reset the flag — caller decides when to reset.
        """
        changed_devices = await self.repo.get_changed_devices()
        return [self._build_payload(device) for device in changed_devices]

    async def get_and_reset_notifications(self) -> List[NotificationPayload]:
        """
        REST mode (with acknowledgement): Returns notifications AND
        resets config_changed = False so they won't repeat.
        """
        changed_devices = await self.repo.get_changed_devices()
        payloads = []

        for device in changed_devices:
            payloads.append(self._build_payload(device))
            await self.repo.reset_config_flag(device.id)
            logger.info(f"Notification sent and flag reset for device_id={device.id}")

        return payloads

    async def poll_and_notify(self) -> AsyncGenerator[str, None]:
        """
        SSE mode: Continuously polls the DB every POLL_INTERVAL_SECONDS.
        Yields Server-Sent Event formatted strings whenever a changed
        device is found.

        SSE format:  data: <json_string>\\n\\n
        """
        logger.info("SSE stream started — polling for config changes...")

        while True:
            try:
                changed_devices = await self.repo.get_changed_devices()

                if changed_devices:
                    for device in changed_devices:
                        payload = self._build_payload(device)

                        # Yield SSE-formatted JSON event
                        sse_data = f"data: {payload.model_dump_json()}\n\n"
                        yield sse_data

                        # Reset flag after notification sent
                        await self.repo.reset_config_flag(device.id)
                        logger.info(
                            f"[SSE] Notification streamed for device_id={device.id}"
                        )
                else:
                    # Send heartbeat to keep connection alive
                    heartbeat = json.dumps({"event": "HEARTBEAT", "message": "No changes"})
                    yield f"data: {heartbeat}\n\n"

            except Exception as e:
                error_event = json.dumps({"event": "ERROR", "message": str(e)})
                logger.error(f"SSE polling error: {e}")
                yield f"data: {error_event}\n\n"

            await asyncio.sleep(settings.POLL_INTERVAL_SECONDS)
