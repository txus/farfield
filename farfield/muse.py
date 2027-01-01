"""Optional BLE transport. Only the synthesis worker decodes and controls the bed."""
import asyncio
from collections import deque
import sys
import threading
import time


class MuseInput:
    def __init__(self, feedback, device):
        try:
            from bleak import BleakClient
        except ImportError as exc:
            raise RuntimeError("Muse playback requires uv run --with bleak farfield play ...") from exc
        self.client_type = BleakClient
        self.device = device
        self.feedback = feedback
        self.pending = deque(maxlen=64)
        self.thread = threading.Thread(target=self._run, daemon=True)
        self.loop = self.task = None
        self.closing = threading.Event()
        self.failure = None
        self.disabled = False
        self.ready = None

    def __enter__(self):
        self.thread.start()
        return self

    def __exit__(self, *exc):
        self.closing.set()
        if self.task is not None:
            try:
                self.loop.call_soon_threadsafe(self.task.cancel)
            except RuntimeError:  # loop closed during teardown
                pass
        self.thread.join(timeout=5)

    def update(self):
        if self.disabled:
            return
        if self.failure:
            self.feedback.reset("disconnected")
            print(f"Muse unavailable ({self.failure}). Continuing at baseline.", file=sys.stderr)
            self.disabled = True
            return
        # The deque drops oldest first. A skipped ordinal breaks continuity.
        for _ in range(len(self.pending)):
            ordinal, arrival, source, data = self.pending.popleft()
            self.feedback.feed(data, epoch=1, ordinal=ordinal, arrival_ns=arrival, source=source)
        self.feedback.tick()
        if self.ready is not None and self.feedback.sample_count:
            try:
                self.loop.call_soon_threadsafe(self.ready.set)
            except RuntimeError:
                pass
            self.ready = None

    def _run(self):
        try:
            asyncio.run(self._listen())
        except asyncio.CancelledError:
            pass
        except Exception as exc:
            self.failure = str(exc) or type(exc).__name__

    async def _listen(self):
        self.loop = asyncio.get_running_loop()
        self.task = asyncio.current_task()
        if self.closing.is_set():
            return
        driver = self.feedback.decoder
        disconnected = asyncio.Event()
        ready = asyncio.Event()
        ordinal = 0
        accepting = False

        def receive(sender, data):
            nonlocal ordinal
            if accepting:
                self.pending.append((ordinal, time.monotonic_ns(), int(sender.uuid[4:8], 16), bytes(data)))
                ordinal += 1

        async def write(index):
            command = driver.command(index)
            if command is None:
                return False
            data, delay = command
            await asyncio.wait_for(client.write_gatt_char(driver.control_uuid, data, response=False), 3)
            if delay:
                await asyncio.sleep(delay)
            return True

        async with self.client_type(self.device, timeout=12,
                                    disconnected_callback=lambda _: disconnected.set()) as client:
            for uuid in (driver.control_uuid, *driver.data_uuids):
                if not client.services.get_characteristic(uuid):
                    raise RuntimeError("Missing Athena characteristic")
            await asyncio.wait_for(client.start_notify(driver.control_uuid, lambda *_: None), 4)
            for uuid in driver.data_uuids:
                await asyncio.wait_for(client.start_notify(uuid, receive), 4)
            try:
                index = 0
                while await write(index):
                    index += 1
                self.ready = ready
                accepting = True
                try:
                    await asyncio.wait_for(ready.wait(), 8)
                except asyncio.TimeoutError:
                    raise RuntimeError("no fresh EEG after setup") from None
                await disconnected.wait()
                raise ConnectionError("headset disconnected")
            finally:
                accepting = False
                if client.is_connected:
                    await write(driver.stop_index)
