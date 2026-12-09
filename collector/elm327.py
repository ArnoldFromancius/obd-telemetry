import asyncio

from bleak import BleakClient


SERVICE_UUID = "0000fff0-0000-1000-8000-00805f9b34fb"
NOTIFY_UUID = "0000fff1-0000-1000-8000-00805f9b34fb"
WRITE_UUID = "0000fff2-0000-1000-8000-00805f9b34fb"


class ELM327:
    def __init__(self, client: BleakClient):
        self.client = client
        self.notifications = asyncio.Queue()

    def handle_notification(self, sender, data):
        self.notifications.put_nowait(bytes(data))

    async def start(self):
        await self.client.start_notify(
            NOTIFY_UUID,
            self.handle_notification
        )

    async def send_command(self, command, timeout=5):
        # Clear any leftover notifications
        while not self.notifications.empty():
            self.notifications.get_nowait()

        # ELM327 commands end with carriage return
        payload = (command.strip() + "\r").encode("ascii")

        await self.client.write_gatt_char(
            WRITE_UUID,
            payload,
            response=True
        )

        response = bytearray()
        deadline = asyncio.get_running_loop().time() + timeout

        while True:
            remaining = deadline - asyncio.get_running_loop().time()

            if remaining <= 0:
                raise TimeoutError(
                    f"Timed out waiting for response to {command}"
                )

            chunk = await asyncio.wait_for(
                self.notifications.get(),
                timeout=remaining
            )

            response.extend(chunk)

            # ELM327 signals the end of its response with >
            if b">" in response:
                break

        return response.decode("ascii", errors="replace")

    async def stop(self):
        await self.client.stop_notify(NOTIFY_UUID)
