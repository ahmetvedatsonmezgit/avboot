import subprocess
import os
import sys

GASTER_SRC_DIR = os.path.expanduser("~/gaster")
GASTER_BIN = os.path.join(GASTER_SRC_DIR, "gaster")


def is_gaster_available() -> bool:
    return os.path.isfile(GASTER_BIN) and os.access(GASTER_BIN, os.X_OK)


def compile_gaster() -> tuple[bool, str]:
    if is_gaster_available():
        return True, "gaster hazir"

    if not os.path.isdir(GASTER_SRC_DIR):
        return False, "gaster kaynak kodu bulunamadi: ~/gaster"

    try:
        r = subprocess.run(
            ["which", "gcc"], capture_output=True, text=True
        )
        if r.returncode != 0:
            return False, "gcc derleyicisi bulunamadi"

        r = subprocess.run(
            ["which", "xxd"], capture_output=True, text=True
        )
        if r.returncode != 0:
            return False, "xxd bulunamadi (vim-common paketi gerekli)"

        r = subprocess.run(
            ["make", "-C", GASTER_SRC_DIR, "libusb"],
            capture_output=True,
            text=True,
            timeout=60
        )
        if r.returncode == 0 and is_gaster_available():
            return True, "gaster basariyla derlendi"

        if "libusb" in r.stderr:
            return False, "libusb-1.0-0-dev paketi gerekli.\nKurulum: sudo apt-get install libusb-1.0-0-dev"

        return False, f"Derleme basarisiz:\n{r.stderr}"
    except FileNotFoundError:
        return False, "make veya derleyici bulunamadi"
    except subprocess.TimeoutExpired:
        return False, "Derleme zaman asimi"


def pwn_device() -> tuple[bool, str]:
    if not is_gaster_available():
        ok, msg = compile_gaster()
        if not ok:
            return False, msg

    try:
        r = subprocess.run(
            [GASTER_BIN, "pwn"],
            capture_output=True,
            text=True,
            timeout=30
        )
        if r.returncode == 0:
            return True, "checkm8 exploit basarili! CIHAZ PWNLENDI."
        return False, f"Exploit basarisiz:\n{r.stdout}\n{r.stderr}"
    except subprocess.TimeoutExpired:
        return False, "Exploit zaman asimi"
    except FileNotFoundError:
        return False, "gaster binary bulunamadi"
    except Exception as e:
        return False, f"Hata: {str(e)}"


def reset_device() -> tuple[bool, str]:
    if not is_gaster_available():
        return False, "gaster bulunamadi"

    try:
        r = subprocess.run(
            [GASTER_BIN, "reset"],
            capture_output=True,
            text=True,
            timeout=10
        )
        if r.returncode == 0:
            return True, "DFU sifirlandi"
        return False, f"Sifirlama basarisiz:\n{r.stderr}"
    except Exception as e:
        return False, f"Hata: {str(e)}"
