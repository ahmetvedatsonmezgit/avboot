import subprocess
import re
from dataclasses import dataclass
from enum import Enum


class DeviceMode(Enum):
    DFU = "DFU"
    RECOVERY = "Kurtarma"
    NORMAL = "Normal"
    UNKNOWN = "Bilinmiyor"


@dataclass
class DeviceInfo:
    ecid: str
    model: str
    ios_version: str
    mode: DeviceMode
    connected: bool
    name: str
    board_config: str


def detect_device() -> DeviceInfo:
    try:
        r = subprocess.run(
            ["irecovery", "-q"],
            capture_output=True,
            text=True,
            timeout=5
        )
        if r.returncode == 0:
            info = _parse_irecovery_query(r.stdout)
            info.connected = True
            return info
    except (subprocess.TimeoutExpired, FileNotFoundError):
        pass

    try:
        r = subprocess.run(
            ["ideviceinfo", "-s"],
            capture_output=True,
            text=True,
            timeout=5
        )
        if r.returncode == 0:
            return _parse_ideviceinfo(r.stdout)
    except (subprocess.TimeoutExpired, FileNotFoundError):
        pass

    return DeviceInfo(
        ecid="", model="", ios_version="", mode=DeviceMode.UNKNOWN,
        connected=False, name="", board_config=""
    )


def _parse_irecovery_query(output: str) -> DeviceInfo:
    ecid = ""
    model = ""
    ios_version = ""
    mode = DeviceMode.UNKNOWN
    board_config = ""

    for line in output.strip().split("\n"):
        if "ECID" in line:
            ecid = line.split(":")[-1].strip()
        elif "MODEL" in line:
            model = line.split(":")[-1].strip()
        elif "PRODUCT" in line:
            model = line.split(":")[-1].strip()
        elif "CPID" in line:
            mode = DeviceMode.DFU
        elif "SRTG" in line:
            mode = DeviceMode.RECOVERY
        elif "BordID" in line:
            board_config = line.split(":")[-1].strip()

    return DeviceInfo(
        ecid=ecid, model=model, ios_version=ios_version,
        mode=mode, connected=True, name="", board_config=board_config
    )


def _parse_ideviceinfo(output: str) -> DeviceInfo:
    model = ""
    ios_version = ""
    name = ""

    for line in output.strip().split("\n"):
        if "ProductType" in line:
            model = line.split(":")[-1].strip()
        elif "ProductVersion" in line:
            ios_version = line.split(":")[-1].strip()
        elif "DeviceName" in line:
            name = line.split(":")[-1].strip()

    return DeviceInfo(
        ecid="", model=model, ios_version=ios_version,
        mode=DeviceMode.NORMAL, connected=True,
        name=name, board_config=""
    )


def check_dfu_mode() -> bool:
    try:
        r = subprocess.run(
            ["irecovery", "-q"],
            capture_output=True,
            text=True,
            timeout=3
        )
        if r.returncode != 0:
            return False
        return "CPID" in r.stdout
    except (subprocess.TimeoutExpired, FileNotFoundError):
        return False


def wait_for_device(timeout_seconds: int = 30) -> bool:
    import time
    start = time.time()
    while time.time() - start < timeout_seconds:
        if detect_device().connected:
            return True
        time.sleep(1)
    return False
