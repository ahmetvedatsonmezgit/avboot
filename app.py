import tkinter as tk
import threading
import os
import time

from core.device import detect_device, DeviceMode, wait_for_device
from core.pwn import pwn_device, compile_gaster, is_gaster_available
from core.boot import tethered_boot, send_command, reboot_normal, get_device_mode_info
from core.firmware import (
    get_available_versions, get_device_name,
    extract_bootloaders, FirmwareInfo
)
from ui.components import (
    RENK, Stil, kart_olustur, log_ekle, durum_goster
)


class AvbootGUI(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("avboot - Tethered Downgrade Araci")
        self.configure(bg=RENK["bg"])
        self.minsize(860, 680)
        self.resizable(True, True)

        self._stil = Stil()

        self.update_idletasks()
        sw = self.winfo_screenwidth()
        sh = self.winfo_screenheight()
        w = min(1100, max(860, sw - 160))
        h = min(850, max(680, sh - 160))
        x = max(0, (sw - w) // 2)
        y = max(0, (sh - h) // 2)
        self.geometry(f"{w}x{h}+{x}+{y}")

        self.after(100, self._goster)
        self.protocol("WM_DELETE_WINDOW", self._kapat)

        self._build_ui()

    def _goster(self):
        self.deiconify()

    def _kapat(self):
        self.destroy()

    def _build_ui(self):
        self.columnconfigure(0, weight=1)
        self.rowconfigure(2, weight=1)

        # --- Ust panel ---
        ust = tk.Frame(self, bg=RENK["bg"], padx=24, pady=16)
        ust.grid(row=0, column=0, sticky="ew")
        ust.columnconfigure(1, weight=1)

        tk.Label(ust, text="avboot",
            bg=RENK["bg"], fg=RENK["fg"],
            font=("Ubuntu", 22, "bold")).grid(row=0, column=0, sticky="w")

        tk.Label(ust, text="checkm8 tabanli tethered downgrade araci",
            bg=RENK["bg"], fg=RENK["fg2"],
            font=("Ubuntu", 10)).grid(row=1, column=0, sticky="w")

        self.durum_lbl = tk.Label(ust,
            text="Cihaz bekleniyor...",
            bg=RENK["bg"], fg=RENK["fg2"],
            font=("Ubuntu", 10), anchor="e")
        self.durum_lbl.grid(row=0, column=1, sticky="e")

        self.cihaz_lbl = tk.Label(ust,
            text="Bagli cihaz yok",
            bg=RENK["bg"], fg=RENK["fg3"],
            font=("Ubuntu", 9), anchor="e")
        self.cihaz_lbl.grid(row=1, column=1, sticky="e")

        # --- Cihaz bilgi paneli ---
        bilgi = tk.Frame(self, bg=RENK["bg"], padx=24)
        bilgi.grid(row=1, column=0, sticky="ew")
        bilgi.columnconfigure(0, weight=1)

        self.bilgi_kart = tk.Frame(bilgi, bg=RENK["bg2"], padx=16, pady=12)
        self.bilgi_kart.pack(fill="x")

        self.bilgi_text = tk.Label(self.bilgi_kart,
            text="Cihaz bilgisi bekleniyor...",
            bg=RENK["bg2"], fg=RENK["fg3"],
            font=("Ubuntu", 10), justify="left", anchor="w")
        self.bilgi_text.pack(fill="x")

        # --- Ana icerik (2 sutun) ---
        icerik = tk.Frame(self, bg=RENK["bg"], padx=24)
        icerik.grid(row=2, column=0, sticky="nsew")
        icerik.columnconfigure(0, weight=1)
        icerik.columnconfigure(1, weight=1)
        icerik.rowconfigure(0, weight=1)

        sol = tk.Frame(icerik, bg=RENK["bg2"], padx=16, pady=16)
        sol.grid(row=0, column=0, sticky="nsew", padx=(0, 8))

        sag = tk.Frame(icerik, bg=RENK["bg2"], padx=16, pady=16)
        sag.grid(row=0, column=1, sticky="nsew", padx=(8, 0))

        sol.columnconfigure(0, weight=1)
        sag.columnconfigure(0, weight=1)
        sag.rowconfigure(3, weight=1)

        # --- Sol sutun: Exploit ve Boot ---
        tk.Label(sol, text="Exploit & Boot",
            bg=RENK["bg2"], fg=RENK["fg"],
            font=("Ubuntu", 14, "bold")).pack(anchor="w", pady=(0, 12))

        self.pwn_btn = tk.Button(sol,
            text="1. checkm8 ile Pwnle",
            bg=RENK["accent"], fg=RENK["fg"],
            font=("Ubuntu", 11, "bold"),
            relief="flat", padx=12, pady=8,
            cursor="hand2",
            command=self._pwn_handler)
        self.pwn_btn.pack(fill="x", pady=(0, 6))

        self.boot_btn = tk.Button(sol,
            text="2. Tethered Boot",
            bg=RENK["bg3"], fg=RENK["fg2"],
            font=("Ubuntu", 11, "bold"),
            relief="flat", padx=12, pady=8,
            state="disabled",
            command=self._boot_handler)
        self.boot_btn.pack(fill="x", pady=(0, 6))

        self.reset_btn = tk.Button(sol,
            text="DFU Sifirla",
            bg=RENK["danger"], fg=RENK["fg"],
            font=("Ubuntu", 10),
            relief="flat", padx=12, pady=6,
            cursor="hand2",
            command=self._reset_handler)
        self.reset_btn.pack(fill="x", pady=(0, 6))

        self.yenile_btn = tk.Button(sol,
            text="Cihazlari Yenile",
            bg=RENK["bg3"], fg=RENK["fg"],
            font=("Ubuntu", 10),
            relief="flat", padx=12, pady=6,
            cursor="hand2",
            command=self._cihaz_tara)
        self.yenile_btn.pack(fill="x")

        # --- Sag sutun: Firmware ve IPSW ---
        tk.Label(sag, text="Firmware Yonetimi",
            bg=RENK["bg2"], fg=RENK["fg"],
            font=("Ubuntu", 14, "bold")).grid(row=0, column=0, sticky="w", pady=(0, 12))

        fw_frame = tk.Frame(sag, bg=RENK["bg2"])
        fw_frame.grid(row=1, column=0, sticky="ew", pady=(0, 8))

        tk.Label(fw_frame, text="IPSW Dosyasi:",
            bg=RENK["bg2"], fg=RENK["fg3"],
            font=("Ubuntu", 10)).pack(anchor="w")

        ipsw_row = tk.Frame(fw_frame, bg=RENK["bg2"])
        ipsw_row.pack(fill="x", pady=(4, 0))

        self.ipsw_path_var = tk.StringVar()
        self.ipsw_entry = tk.Entry(ipsw_row,
            textvariable=self.ipsw_path_var,
            bg=RENK["bg3"], fg=RENK["fg"],
            font=("Ubuntu", 9),
            relief="flat", insertbackground=RENK["fg"])
        self.ipsw_entry.pack(side="left", fill="x", expand=True, padx=(0, 6))

        self.ipsw_btn = tk.Button(ipsw_row,
            text="Gozat",
            bg=RENK["accent"], fg=RENK["fg"],
            font=("Ubuntu", 9),
            relief="flat", padx=8, pady=4,
            cursor="hand2",
            command=self._ipsw_sec)
        self.ipsw_btn.pack(side="right")

        surum_frame = tk.Frame(sag, bg=RENK["bg2"])
        surum_frame.grid(row=2, column=0, sticky="ew", pady=(0, 12))

        tk.Label(surum_frame, text="Hedef iOS Surumu:",
            bg=RENK["bg2"], fg=RENK["fg3"],
            font=("Ubuntu", 10)).pack(anchor="w")

        hedef_row = tk.Frame(surum_frame, bg=RENK["bg2"])
        hedef_row.pack(fill="x", pady=(4, 0))

        self.hedef_var = tk.StringVar()
        self.hedef_entry = tk.Entry(hedef_row,
            textvariable=self.hedef_var,
            bg=RENK["bg3"], fg=RENK["fg"],
            font=("Ubuntu", 9),
            relief="flat", insertbackground=RENK["fg"])
        self.hedef_entry.pack(side="left", fill="x", expand=True, padx=(0, 6))

        self.surum_btn = tk.Button(hedef_row,
            text="Surumleri Getir",
            bg=RENK["accent"], fg=RENK["fg"],
            font=("Ubuntu", 9),
            relief="flat", padx=8, pady=4,
            cursor="hand2",
            command=self._surumleri_getir)
        self.surum_btn.pack(side="right")

        # --- Log alani ---
        log_label = tk.Label(sag, text="Islem Gecmisi",
            bg=RENK["bg2"], fg=RENK["fg"],
            font=("Ubuntu", 12, "bold"), anchor="w")
        log_label.grid(row=3, column=0, sticky="ew", pady=(0, 4))

        log_frame = tk.Frame(sag, bg=RENK["bg3"])
        log_frame.grid(row=4, column=0, sticky="nsew")
        log_frame.rowconfigure(0, weight=1)
        log_frame.columnconfigure(0, weight=1)

        self.log_text = tk.Text(log_frame,
            bg=RENK["bg3"], fg=RENK["fg3"],
            font=("Ubuntu Mono", 9),
            relief="flat", bd=0,
            padx=10, pady=10,
            highlightthickness=0)
        self.log_text.grid(row=0, column=0, sticky="nsew")

        scroll = tk.Scrollbar(log_frame,
            command=self.log_text.yview,
            bg=RENK["bg3"])
        scroll.grid(row=0, column=1, sticky="ns")
        self.log_text.config(yscrollcommand=scroll.set)

        # --- Alt durum cubugu ---
        alt = tk.Frame(self, bg=RENK["bg"], padx=24, pady=6)
        alt.grid(row=3, column=0, sticky="ew")

        self.alt_durum = tk.Label(alt,
            text="Hazir",
            bg=RENK["bg"], fg=RENK["fg2"],
            font=("Ubuntu", 9))
        self.alt_durum.pack(side="left")

        gaster_durum = "Hazir" if is_gaster_available() else "Derlenmedi"
        tk.Label(alt,
            text=f"gaster: {gaster_durum}",
            bg=RENK["bg"], fg=RENK["fg2"],
            font=("Ubuntu", 9)).pack(side="right")

        # Ilk tarama
        self.after(500, self._cihaz_tara)

    def _cihaz_tara(self):
        self.alt_durum.config(text="Cihaz taranıyor...")
        threading.Thread(target=self._cihaz_tara_thread, daemon=True).start()

    def _cihaz_tara_thread(self):
        cihaz = detect_device()
        self.after(0, self._cihaz_guncelle, cihaz)

    def _cihaz_guncelle(self, cihaz):
        if cihaz.connected:
            model_adi = get_device_name(cihaz.model)
            if cihaz.mode == DeviceMode.DFU:
            # Exploit adi checkm8 icin
                self.bilgi_text.config(
                    text=f"{model_adi} ({cihaz.model})\n"
                         f"Mod: DFU - checkm8 exploit icin hazir!\n"
                         f"ECID: {cihaz.ecid}\n"
                         f"Board: {cihaz.board_config}")

                self.durum_lbl.config(text="DFU modunda cihaz bulundu", fg=RENK["success"])
                self.pwn_btn.config(bg=RENK["accent"], state="normal")
            elif cihaz.mode == DeviceMode.RECOVERY:
                self.bilgi_text.config(
                    text=f"{model_adi} ({cihaz.model})\n"
                         f"Mod: Kurtarma Modu\n"
                         f"ECID: {cihaz.ecid}")
                self.durum_lbl.config(text="Kurtarma modunda cihaz", fg=RENK["warning"])
            else:
                self.bilgi_text.config(
                    text=f"{model_adi} ({cihaz.model})\n"
                         f"iOS: {cihaz.ios_version}\n"
                         f"Mod: Normal\n"
                         f"Ad: {cihaz.name}")
                self.durum_lbl.config(text="Normal modda cihaz", fg=RENK["fg2"])
                self.pwn_btn.config(state="disabled")

            self.cihaz_lbl.config(text=cihaz.ecid[:16] + "..." if len(cihaz.ecid) > 16 else cihaz.ecid)
            log_ekle(self.log_text, f"Cihaz bulundu: {model_adi} ({cihaz.mode.value})", "ok")
        else:
            self.bilgi_text.config(text="Cihaz bulunamadi.\nTelefonu DFU modunda baglayin.")
            self.durum_lbl.config(text="Bagli cihaz yok", fg=RENK["danger"])
            self.cihaz_lbl.config(text="---")
            self.pwn_btn.config(state="disabled")

        self.alt_durum.config(text="Hazir")

    def _pwn_handler(self):
        self.pwn_btn.config(state="disabled", text="Pwnleniyor...")
        self.alt_durum.config(text="checkm8 exploit calistiriliyor...")
        threading.Thread(target=self._pwn_thread, daemon=True).start()

    def _pwn_thread(self):
        log_ekle(self.log_text, "checkm8 exploit baslatiliyor...", "info")
        log_ekle(self.log_text, "Cihazin DFU modunda oldugundan emin olun!", "warning")

        ok, msg = pwn_device()
        self.after(0, self._pwn_sonuc, ok, msg)

    def _pwn_sonuc(self, ok, msg):
        if ok:
            log_ekle(self.log_text, msg, "ok")
            self.boot_btn.config(bg=RENK["accent"], state="normal")
            durum_goster(self.alt_durum, "Cihaz pwnlendi - Boot icin hazir", "ok")
        else:
            log_ekle(self.log_text, msg, "error")
            durum_goster(self.alt_durum, "Exploit basarisiz", "error")

        self.pwn_btn.config(state="normal", text="1. checkm8 ile Pwnle")

    def _boot_handler(self):
        ipsw = self.ipsw_path_var.get().strip()
        hedef = self.hedef_var.get().strip()

        if not ipsw or not os.path.isfile(ipsw):
            log_ekle(self.log_text, "IPSW dosyasi gecersiz!", "error")
            return

        if not hedef:
            log_ekle(self.log_text, "Hedef iOS surumu girilmedi!", "error")
            return

        self.boot_btn.config(state="disabled", text="Boot ediliyor...")
        threading.Thread(target=self._boot_thread, args=(ipsw,), daemon=True).start()

    def _boot_thread(self, ipsw_path):
        log_ekle(self.log_text, "Bootloader dosyalari ayiklaniyor...", "info")
        import tempfile
        tmpdir = tempfile.mkdtemp(prefix="avboot_")
        bootloaders = extract_bootloaders(ipsw_path, tmpdir)

        if not bootloaders:
            log_ekle(self.log_text, "IPSW icinde iBSS/iBEC bulunamadi!", "error")
            self.after(0, self._boot_sonuc, False)
            return

        ibss = None
        ibec = None
        for name, path in bootloaders.items():
            if "iBSS" in name.upper():
                ibss = path
            elif "iBEC" in name.upper():
                ibec = path

        if not ibss or not ibec:
            log_ekle(self.log_text, "iBSS veya iBEC bulunamadi!", "error")
            self.after(0, self._boot_sonuc, False)
            return

        log_ekle(self.log_text, f"iBSS: {os.path.basename(ibss)}", "info")
        log_ekle(self.log_text, f"iBEC: {os.path.basename(ibec)}", "info")

        adimlar = tethered_boot(ibss, ibec, "")

        for adim in adimlar:
            self.after(0, log_ekle, self.log_text, adim["message"], adim["status"])

        import shutil
        shutil.rmtree(tmpdir, ignore_errors=True)
        self.after(0, self._boot_sonuc, True)

    def _boot_sonuc(self, ok):
        if ok:
            durum_goster(self.alt_durum, "Tethered boot tamamlandi", "ok")
            log_ekle(self.log_text, "Cihaz aciliyor...", "ok")
        else:
            durum_goster(self.alt_durum, "Boot basarisiz", "error")
        self.boot_btn.config(state="normal", text="2. Tethered Boot")

    def _reset_handler(self):
        self.alt_durum.config(text="DFU sifirlaniyor...")
        threading.Thread(target=self._reset_thread, daemon=True).start()

    def _reset_thread(self):
        from core.pwn import reset_device
        ok, msg = reset_device()
        self.after(0, log_ekle, self.log_text, msg, "ok" if ok else "error")
        self.after(0, durum_goster, self.alt_durum, msg, "ok" if ok else "error")

    def _ipsw_sec(self):
        from tkinter import filedialog
        dosya = filedialog.askopenfilename(
            title="IPSW dosyasi secin",
            filetypes=[("IPSW", "*.ipsw"), ("Tum dosyalar", "*.*")]
        )
        if dosya:
            self.ipsw_path_var.set(dosya)
            log_ekle(self.log_text, f"IPSW secildi: {os.path.basename(dosya)}", "info")

    def _surumleri_getir(self):
        cihaz = detect_device()
        if not cihaz.connected or not cihaz.model:
            log_ekle(self.log_text, "Once cihazi baglayin!", "warning")
            return

        model = cihaz.model
        self.alt_durum.config(text=f"{model} icin surumler aliniyor...")
        threading.Thread(target=self._surum_thread, args=(model,), daemon=True).start()

    def _surum_thread(self, model):
        surumler = get_available_versions(model)
        self.after(0, self._surum_sonuc, surumler, model)

    def _surum_sonuc(self, surumler, model):
        if not surumler:
            log_ekle(self.log_text, f"{model} icin surum bilgisi alinamadi", "error")
            self.alt_durum.config(text="Surum bilgisi alinamadi")
            return

        model_adi = get_device_name(model)
        log_ekle(self.log_text, f"{model_adi} ({model}) icin {len(surumler)} surum bulundu:", "ok")
        for fw in surumler[:20]:
            imza = "IMZALI" if fw.signed else "Kapali"
            log_ekle(self.log_text,
                f"  iOS {fw.version} ({fw.buildid}) - {imza}", "ok")
        self.alt_durum.config(text=f"{len(surumler)} surum listelendi")
