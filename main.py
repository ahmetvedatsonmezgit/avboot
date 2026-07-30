#!/usr/bin/env python3
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from ui.app import AvbootGUI


def main():
    from core.pwn import compile_gaster
    ok, msg = compile_gaster()
    if ok:
        print("[+] gaster basariyla hazirlandi")
    else:
        print("[*] gaster derlenemedi, el ile derlemeniz gerekebilir")
        print(f"    {msg}")

    app = AvbootGUI()
    app.mainloop()


if __name__ == "__main__":
    main()
