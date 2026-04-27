"""Mock External Device APIs — simulates real hardware for gates and lights."""

import random
from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI(title="Mock Device APIs", version="1.0.0")


# ── Models ────────────────────────────────────────────────────────────────

class GateStatusResponse(BaseModel):
    device_id: str
    is_open: bool
    is_locked: bool

class GateCommandRequest(BaseModel):
    command: str  # open, close, lock, unlock

class GateCommandResponse(BaseModel):
    device_id: str
    command: str
    acknowledged: bool = True

class LightStatusResponse(BaseModel):
    device_id: str
    is_on: bool
    brightness: int

class LightCommandRequest(BaseModel):
    command: str  # turn-on, turn-off, brightness
    brightness: int | None = None

class LightCommandResponse(BaseModel):
    device_id: str
    command: str
    brightness: int | None = None
    acknowledged: bool = True


# ── In-memory state (random but consistent per device_id) ─────────────────

# Simple state storage — persists for the lifetime of the process
_gate_states: dict[str, dict] = {}
_light_states: dict[str, dict] = {}


def _get_gate_state(device_id: str) -> dict:
    if device_id not in _gate_states:
        _gate_states[device_id] = {
            "is_open": random.choice([True, False]),
            "is_locked": random.choice([True, False]),
        }
    return _gate_states[device_id]


def _get_light_state(device_id: str) -> dict:
    if device_id not in _light_states:
        _light_states[device_id] = {
            "is_on": random.choice([True, False]),
            "brightness": random.randint(0, 100),
        }
    return _light_states[device_id]


# ── Gates Endpoints ──────────────────────────────────────────────────────

@app.get("/gates/{device_id}/status", response_model=GateStatusResponse)
async def get_gate_status(device_id: str):
    state = _get_gate_state(device_id)
    return GateStatusResponse(device_id=device_id, **state)


@app.post("/gates/{device_id}/command", response_model=GateCommandResponse)
async def gate_command(device_id: str, body: GateCommandRequest):
    state = _get_gate_state(device_id)
    # Update in-memory state based on command
    if body.command == "open":
        state["is_open"] = True
        state["is_locked"] = False
    elif body.command == "close":
        state["is_open"] = False
    elif body.command == "lock":
        state["is_locked"] = True
    elif body.command == "unlock":
        state["is_locked"] = False
    return GateCommandResponse(device_id=device_id, command=body.command)


# ── Lights Endpoints ─────────────────────────────────────────────────────

@app.get("/lights/{device_id}/status", response_model=LightStatusResponse)
async def get_light_status(device_id: str):
    state = _get_light_state(device_id)
    return LightStatusResponse(device_id=device_id, **state)


@app.post("/lights/{device_id}/command", response_model=LightCommandResponse)
async def light_command(device_id: str, body: LightCommandRequest):
    state = _get_light_state(device_id)
    if body.command == "turn-on":
        state["is_on"] = True
        state["brightness"] = body.brightness if body.brightness is not None else 100
    elif body.command == "turn-off":
        state["is_on"] = False
    elif body.command == "brightness" and body.brightness is not None:
        state["brightness"] = body.brightness
        state["is_on"] = True
    return LightCommandResponse(
        device_id=device_id,
        command=body.command,
        brightness=body.brightness,
    )


# ── Cameras Endpoints ─────────────────────────────────────────────────────

_camera_states: dict[str, dict] = {}

class CameraStatusResponse(BaseModel):
    device_id: str
    is_recording: bool
    stream_url: str | None = None

class CameraCommandRequest(BaseModel):
    command: str  # start-recording, stop-recording

class CameraCommandResponse(BaseModel):
    device_id: str
    command: str
    acknowledged: bool = True

def _get_camera_state(device_id: str) -> dict:
    if device_id not in _camera_states:
        _camera_states[device_id] = {
            "is_recording": random.choice([True, False]),
            "stream_url": f"rtsp://camera.local/{device_id}/stream" if random.choice([True, False]) else None,
        }
    return _camera_states[device_id]

@app.get("/cameras/{device_id}/status", response_model=CameraStatusResponse)
async def get_camera_status(device_id: str):
    state = _get_camera_state(device_id)
    return CameraStatusResponse(device_id=device_id, **state)

@app.post("/cameras/{device_id}/command", response_model=CameraCommandResponse)
async def camera_command(device_id: str, body: CameraCommandRequest):
    state = _get_camera_state(device_id)
    if body.command == "start-recording":
        state["is_recording"] = True
        state["stream_url"] = f"rtsp://camera.local/{device_id}/stream"
    elif body.command == "stop-recording":
        state["is_recording"] = False
        state["stream_url"] = None
    return CameraCommandResponse(device_id=device_id, command=body.command)


# ── Custom Devices Endpoints ─────────────────────────────────────────────

_custom_device_states: dict[str, dict] = {}

class CustomDeviceStatusResponse(BaseModel):
    device_id: str
    state: str

class CustomDeviceCommandRequest(BaseModel):
    command: str
    params: dict | None = None

class CustomDeviceCommandResponse(BaseModel):
    device_id: str
    command: str
    acknowledged: bool = True

def _get_custom_device_state(device_id: str) -> dict:
    if device_id not in _custom_device_states:
        _custom_device_states[device_id] = {
            "state": random.choice(["on", "off", "idle", "active"]),
        }
    return _custom_device_states[device_id]

@app.get("/custom-devices/{device_id}/status", response_model=CustomDeviceStatusResponse)
async def get_custom_device_status(device_id: str):
    state = _get_custom_device_state(device_id)
    return CustomDeviceStatusResponse(device_id=device_id, **state)

@app.post("/custom-devices/{device_id}/command", response_model=CustomDeviceCommandResponse)
async def custom_device_command(device_id: str, body: CustomDeviceCommandRequest):
    state = _get_custom_device_state(device_id)
    # Update state based on command
    if body.command in ("on", "turn-on"):
        state["state"] = "on"
    elif body.command in ("off", "turn-off"):
        state["state"] = "off"
    else:
        state["state"] = body.command
    return CustomDeviceCommandResponse(device_id=device_id, command=body.command)

# ── Health ────────────────────────────────────────────────────────────────

@app.get("/health")
async def health_check():
    return {"status": "ok", "service": "mock-device-apis"}
