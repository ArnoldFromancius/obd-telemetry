import asyncio

from bleak import BleakClient, BleakScanner
from collector.elm327 import ELM327

OBD_NAME = "OBDII"


async def find_adapter():
    print("Searching for OBD adapter...")

    devices = await BleakScanner.discover(timeout=10)

    for device in devices:
        if device.name and OBD_NAME in device.name.upper():
            print(f"Found adapter: {device.name}")
            return device

    print("OBD adapter not found.")
    return None


async def main():
    device = await find_adapter()

    if device is None:
        return

    async with BleakClient(device) as client:
        print(f"Connected: {client.is_connected}")

        elm = ELM327(client)

        await elm.start()

        try:
            response = await elm.send_command("ATI")
            print("Adapter response:")
            print(response)
        finally:
            await elm.stop()


if __name__ == "__main__":
    asyncio.run(main())
