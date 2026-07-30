import os
import zipfile
import json
import urllib.request
import urllib.error
import tempfile
from dataclasses import dataclass
from typing import Optional


IPSW_ME_API = "https://api.ipsw.me/v4"


@dataclass
class FirmwareInfo:
    version: str
    buildid: str
    url: str
    signed: bool
    filesize: int


def get_available_versions(device_model: str) -> list[FirmwareInfo]:
    url = f"{IPSW_ME_API}/device/{device_model}?type=ipsw"
    try:
        req = urllib.request.Request(url, headers={
            "User-Agent": "avboot/1.0"
        })
        with urllib.request.urlopen(req, timeout=15) as resp:
            data = json.loads(resp.read().decode())

        versions = []
        for fw in data.get("firmwares", []):
            versions.append(FirmwareInfo(
                version=fw.get("version", ""),
                buildid=fw.get("buildid", ""),
                url=fw.get("url", ""),
                signed=fw.get("signed", False),
                filesize=fw.get("filesize", 0)
            ))
        return versions
    except (urllib.error.URLError, json.JSONDecodeError, KeyError) as e:
        return []


def get_device_name(model: str) -> str:
    names = {
        "iPhone1,1": "iPhone 2G",
        "iPhone1,2": "iPhone 3G",
        "iPhone2,1": "iPhone 3GS",
        "iPhone3,1": "iPhone 4",
        "iPhone3,2": "iPhone 4 Rev A",
        "iPhone3,3": "iPhone 4 CDMA",
        "iPhone4,1": "iPhone 4S",
        "iPhone5,1": "iPhone 5",
        "iPhone5,2": "iPhone 5",
        "iPhone5,3": "iPhone 5C",
        "iPhone5,4": "iPhone 5C",
        "iPhone6,1": "iPhone 5S",
        "iPhone6,2": "iPhone 5S",
        "iPhone7,1": "iPhone 6 Plus",
        "iPhone7,2": "iPhone 6",
        "iPhone8,1": "iPhone 6S",
        "iPhone8,2": "iPhone 6S Plus",
        "iPhone8,4": "iPhone SE",
        "iPhone9,1": "iPhone 7",
        "iPhone9,2": "iPhone 7 Plus",
        "iPhone9,3": "iPhone 7",
        "iPhone9,4": "iPhone 7 Plus",
        "iPhone10,1": "iPhone 8",
        "iPhone10,2": "iPhone 8 Plus",
        "iPhone10,3": "iPhone X",
        "iPhone10,4": "iPhone 8",
        "iPhone10,5": "iPhone 8 Plus",
        "iPhone10,6": "iPhone X",
        "iPhone11,2": "iPhone XS",
        "iPhone11,4": "iPhone XS Max",
        "iPhone11,6": "iPhone XS Max",
        "iPhone11,8": "iPhone XR",
        "iPhone12,1": "iPhone 11",
        "iPhone12,3": "iPhone 11 Pro",
        "iPhone12,5": "iPhone 11 Pro Max",
        "iPhone12,8": "iPhone SE 2",
        "iPhone13,1": "iPhone 12 Mini",
        "iPhone13,2": "iPhone 12",
        "iPhone13,3": "iPhone 12 Pro",
        "iPhone13,4": "iPhone 12 Pro Max",
        "iPhone14,2": "iPhone 13 Pro",
        "iPhone14,3": "iPhone 13 Pro Max",
        "iPhone14,4": "iPhone 13 Mini",
        "iPhone14,5": "iPhone 13",
        "iPhone14,6": "iPhone SE 3",
        "iPhone14,7": "iPhone 14",
        "iPhone14,8": "iPhone 14 Plus",
        "iPhone15,2": "iPhone 14 Pro",
        "iPhone15,3": "iPhone 14 Pro Max",
    }
    return names.get(model, model)


def extract_bootloaders(ipsw_path: str, dest_dir: str) -> dict[str, str]:
    if not os.path.isfile(ipsw_path):
        return {}
    if not os.path.isdir(dest_dir):
        os.makedirs(dest_dir, exist_ok=True)

    result = {}
    try:
        with zipfile.ZipFile(ipsw_path, "r") as z:
            for name in z.namelist():
                basename = os.path.basename(name)
                if basename.startswith("iBSS") or basename.startswith("iBEC"):
                    out = os.path.join(dest_dir, basename)
                    with z.open(name) as src, open(out, "wb") as dst:
                        dst.write(src.read())
                    result[basename] = out
    except zipfile.BadZipFile:
        pass
    return result
