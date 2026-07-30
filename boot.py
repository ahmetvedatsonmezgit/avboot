import subprocess
import os
import tempfile
import shutil


def send_file_to_device(file_path: str) -> tuple[bool, str]:
    if not os.path.isfile(file_path):
        return False, f"Dosya bulunamadi: {file_path}"

    try:
        r = subprocess.run(
            ["irecovery", "-f", file_path],
            capture_output=True,
            text=True,
            timeout=30
        )
        if r.returncode == 0:
            return True, f"{os.path.basename(file_path)} gonderildi"
        return False, f"Gonderim basarisiz:\n{r.stderr}"
    except subprocess.TimeoutExpired:
        return False, "Zaman asimi"
    except FileNotFoundError:
        return False, "irecovery bulunamadi"
    except Exception as e:
        return False, f"Hata: {str(e)}"


def send_command(command: str) -> tuple[bool, str]:
    try:
        r = subprocess.run(
            ["irecovery", "-c", command],
            capture_output=True,
            text=True,
            timeout=15
        )
        if r.returncode == 0:
            return True, f"Komut gonderildi: {command}"
        return False, f"Komut basarisiz:\n{r.stderr}"
    except subprocess.TimeoutExpired:
        return False, "Zaman asimi"
    except FileNotFoundError:
        return False, "irecovery bulunamadi"
    except Exception as e:
        return False, f"Hata: {str(e)}"


def tethered_boot(iBSS_path: str, iBEC_path: str, device_model: str) -> list[dict]:
    steps = []

    if not os.path.isfile(iBSS_path):
        steps.append({"status": "error", "message": f"iBSS bulunamadi: {iBSS_path}"})
        return steps
    if not os.path.isfile(iBEC_path):
        steps.append({"status": "error", "message": f"iBEC bulunamadi: {iBEC_path}"})
        return steps

    steps.append({"status": "info", "message": "iBSS gonderiliyor..."})
    ok, msg = send_file_to_device(iBSS_path)
    steps.append({"status": "ok" if ok else "error", "message": msg})
    if not ok:
        return steps

    steps.append({"status": "info", "message": "iBSS calistiriliyor..."})
    ok, msg = send_command("go")
    steps.append({"status": "ok" if ok else "error", "message": msg})

    steps.append({"status": "info", "message": "iBEC gonderiliyor..."})
    ok, msg = send_file_to_device(iBEC_path)
    steps.append({"status": "ok" if ok else "error", "message": msg})

    steps.append({"status": "info", "message": "iBEC calistiriliyor..."})
    ok, msg = send_command("go")
    steps.append({"status": "ok" if ok else "error", "message": msg})

    steps.append({
        "status": "info",
        "message": "Tethered boot tamamlandi. Cihaz aciliyor..."
    })

    return steps


def reboot_normal() -> tuple[bool, str]:
    return send_command("reboot")


def get_device_mode_info() -> str:
    try:
        r = subprocess.run(
            ["irecovery", "-q"],
            capture_output=True,
            text=True,
            timeout=5
        )
        if r.returncode == 0:
            return r.stdout.strip()
        return "Cihaz bulunamadi"
    except FileNotFoundError:
        return "irecovery kurulu degil"
    except Exception as e:
        return f"Hata: {str(e)}"
