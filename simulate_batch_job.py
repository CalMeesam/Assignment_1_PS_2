"""
simulate_batch_job.py
─────────────────────
Simulates a batch job that marks random devices as config_changed=True.
Run this in a separate terminal while the API is running to test notifications.

Usage:
    python simulate_batch_job.py
"""

import asyncio
import random
import httpx

BASE_URL = "http://localhost:8000/deviceConfigNotification"

SAMPLE_DEVICES = [
    {"device_ip": "192.168.1.10", "device_details": "Router - Floor 1"},
    {"device_ip": "192.168.1.11", "device_details": "Switch - Floor 2"},
    {"device_ip": "10.0.0.5",     "device_details": "Firewall - DMZ"},
    {"device_ip": "10.0.0.6",     "device_details": "Access Point - Lobby"},
]


async def seed_devices(client: httpx.AsyncClient):
    """Create sample devices if they don't exist yet."""
    print("Seeding devices...")
    for device in SAMPLE_DEVICES:
        try:
            resp = await client.post(f"{BASE_URL}/devices", json=device)
            if resp.status_code == 201:
                print(f"  Created device: {device['device_ip']}")
            else:
                print(f"  Device exists or error: {device['device_ip']} ({resp.status_code})")
        except Exception as e:
            print(f"  Error seeding {device['device_ip']}: {e}")


async def trigger_config_change(client: httpx.AsyncClient):
    """Randomly pick a device and set config_changed=True."""
    # Get all devices
    resp = await client.get(f"{BASE_URL}/devices")
    devices = resp.json()

    if not devices:
        print("No devices found. Run seeding first.")
        return

    device = random.choice(devices)
    device_id = device["id"]

    resp = await client.patch(
        f"{BASE_URL}/devices/{device_id}",
        json={"config_changed": True},
    )
    print(f"[Batch Job] Set config_changed=True for device_id={device_id} ({device['device_ip']})")


async def main():
    async with httpx.AsyncClient() as client:
        await seed_devices(client)
        print("\nBatch job simulator running — triggering changes every 8 seconds...")
        print("Open another terminal and run:")
        print("  curl http://localhost:8000/deviceConfigNotification/notifications")
        print("  OR stream: curl -N http://localhost:8000/deviceConfigNotification/notifications/stream\n")

        while True:
            await asyncio.sleep(8)
            await trigger_config_change(client)


if __name__ == "__main__":
    asyncio.run(main())
