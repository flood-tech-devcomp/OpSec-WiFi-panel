import os
import sys
import platform
import random
import string
import tkinter as tk

def is_root():
    try: return os.getuid() == 0
    except: return False

def run_cmd(cmd):
    return os.system(cmd) == 0

class OpsecControlPanel:
    def __init__(self, root):
        self.root = root
        self.root.title("OPSEC Wi-Fi Control Panel")
        self.root.geometry("480x560")
        self.root.configure(bg="#111111")

        # Title Block
        tk.Label(root, text="HARDWARE DEFENSE CONTROL", font=("Arial", 14, "bold"), fg="#ff3333", bg="#111111").pack(pady=15)

        # Status Window
        self.status = tk.Label(root, text="System Isolation State: Nominal", font=("Arial", 11), fg="#00ff00", bg="#111111")
        self.status.pack(pady=5)

        # Emergency Panic Action Block
        panic_frame = tk.LabelFrame(root, text=" DEFCON COUNTERMEASURES ", font=("Arial", 10, "bold"), fg="#ff3333", bg="#111111", bd=2, relief="groove")
        panic_frame.pack(pady=10, padx=20, fill="x")
        tk.Button(panic_frame, text="TOTAL PANIC CUTOFF", font=("Arial", 12, "bold"), bg="#ff0000", fg="white", activebackground="#aa0000", height=2, command=self.panic_switch).pack(fill="x", padx=15, pady=10)

        # Core Modular Grid Elements
        frame = tk.LabelFrame(root, text=" ADVANCED CONFIGURATION ", font=("Arial", 10, "bold"), fg="#ffffff", bg="#111111", bd=1, relief="solid")
        frame.pack(pady=10, padx=20, fill="both", expand=True)

        # Hardware Modules
        tk.Label(frame, text="Wireless Radio Modules", font=("Arial", 10, "bold"), fg="#aaaaaa", bg="#111111").grid(row=0, column=0, columnspan=2, padx=15, pady=(10, 2), sticky="w")
        tk.Button(frame, text="KILL WI-FI", font=("Arial", 9, "bold"), bg="#882222", fg="white", width=16, command=self.kill_wifi).grid(row=1, column=0, padx=15, pady=5)
        tk.Button(frame, text="Enable Wi-Fi", font=("Arial", 9), bg="#226622", fg="white", width=16, command=self.enable_wifi).grid(row=1, column=1, padx=15, pady=5)

        tk.Button(frame, text="KILL BLUETOOTH", font=("Arial", 9, "bold"), bg="#882222", fg="white", width=16, command=self.kill_bt).grid(row=2, column=0, padx=15, pady=5)
        tk.Button(frame, text="Enable BT", font=("Arial", 9), bg="#226622", fg="white", width=16, command=self.enable_bt).grid(row=2, column=1, padx=15, pady=5)

        # Tracking Protections & Anonymization
        tk.Label(frame, text="Anti-Forensics & Privacy", font=("Arial", 10, "bold"), fg="#aaaaaa", bg="#111111").grid(row=3, column=0, columnspan=2, padx=15, pady=(20, 2), sticky="w")
        tk.Button(frame, text="SPOOF WI-FI MAC", font=("Arial", 9, "bold"), bg="#3b5998", fg="white", width=16, command=self.spoof_identity).grid(row=4, column=0, padx=15, pady=5)
        tk.Button(frame, text="MASK HOSTNAME", font=("Arial", 9, "bold"), bg="#2c6a6a", fg="white", width=16, command=self.anonymize_host).grid(row=4, column=1, padx=15, pady=5)
        tk.Button(frame, text="PURGE RAM CACHE", font=("Arial", 9, "bold"), bg="#6a3b98", fg="white", width=16, command=self.purge_ram).grid(row=5, column=0, columnspan=2, padx=15, pady=10, sticky="ew")

    def set_status(self, text, color="#aaaaaa"):
        self.status.config(text=f"Status: {text}", fg=color)

    def kill_wifi(self):
        if run_cmd('nmcli radio wifi off'): self.set_status("Wi-Fi Terminated", "#ff3333")

    def enable_wifi(self):
        if run_cmd('nmcli radio wifi on'): self.set_status("Wi-Fi active", "#33cc33")

    def kill_bt(self):
        if run_cmd('rfkill block bluetooth'): self.set_status("Bluetooth Radio Offline", "#ff3333")

    def enable_bt(self):
        if run_cmd('rfkill unblock bluetooth'): self.set_status("Bluetooth Active", "#33cc33")

    def panic_switch(self):
        run_cmd('nmcli radio wifi off')
        run_cmd('rfkill block bluetooth')
        run_cmd('sync && echo 3 > /proc/sys/vm/drop_caches')
        self.set_status("TOTAL AIRBORNE ISOLATION & MEMORY PURGED", "#ff0000")

    def purge_ram(self):
        run_cmd("sync")
        if run_cmd("echo 3 > /proc/sys/vm/drop_caches"):
            self.set_status("RAM volatile cache lines drops forced", "#cc33ff")

    def anonymize_host(self):
        new_host = "host-" + "".join(random.choices(string.ascii_lowercase + string.digits, k=8))
        if run_cmd(f"hostnamectl set-hostname {new_host}"):
            self.set_status(f"Hostname Scrambled: {new_host}", "#22ccaa")

    def spoof_identity(self):
        first = random.choice(["02", "06", "0A", "0E"])
        mac = f"{first}:" + ":".join(f"{random.randint(0, 255):02x}" for _ in range(5))
        interfaces = os.popen("ip -br link show | awk '$1 ~ /^w/ {print $1}'").read().strip().split()
        if not interfaces:
            self.set_status("No active wireless modules resolved", "#ff3333")
            return
        for iface in interfaces:
            run_cmd(f"ip link set dev {iface} down")
            run_cmd(f"ip link set dev {iface} address {mac}")
            run_cmd(f"ip link set dev {iface} up")
        self.set_status(f"MAC Layer Spoofed to: {mac}", "#3399ff")

if __name__ == "__main__":
    if platform.system() != "Linux": sys.exit(1)
    if not is_root():
        print("[!] Sudo system authorization context required.")
        sys.exit(1)

    root = tk.Tk()
    app = OpsecControlPanel(root)
    root.mainloop()
