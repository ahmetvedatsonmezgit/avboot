#!/bin/bash
# avboot bagimliliklari kurulum scripti
# sudo gerektiren paketler icin kullanici sifresi istenebilir

set -e

echo "[*] avboot - Tethered Downgrade Araci"
echo "[*] Bagimliliklari kontrol ediliyor..."

eksik=()

# libimobiledevice
if ! dpkg -l libimobiledevice-utils 2>/dev/null | grep -q "^ii"; then
    eksik+=("libimobiledevice-utils")
fi

# libusb gelistirme kutuphanesi (gaster derlemek icin)
if ! dpkg -l libusb-1.0-0-dev 2>/dev/null | grep -q "^ii"; then
    eksik+=("libusb-1.0-0-dev")
fi

# python3-tk
if ! dpkg -l python3-tk 2>/dev/null | grep -q "^ii"; then
    eksik+=("python3-tk")
fi

# build-essential
if ! dpkg -l build-essential 2>/dev/null | grep -q "^ii"; then
    eksik+=("build-essential")
fi

if [ ${#eksik[@]} -eq 0 ]; then
    echo "[+] Tum bagimliliklar mevcut"
else
    echo "[*] Eksik paketler: ${eksik[*]}"
    echo "[*] Kurulum icin sudo gerekiyor..."
    sudo apt-get install -y "${eksik[@]}"
    echo "[+] Paketler kuruldu"
fi

# gaster derle
echo "[*] gaster derleniyor..."
cd ~/gaster 2>/dev/null || {
    echo "[!] ~/gaster dizini bulunamadi"
    exit 1
}

make libusb 2>&1 && echo "[+] gaster basariyla derlendi" || echo "[!] gaster derlenemedi"

echo "[*] Kurulum tamamlandi"
echo "[*] Kullanmak icin: cd ~/avboot && python3 main.py"
