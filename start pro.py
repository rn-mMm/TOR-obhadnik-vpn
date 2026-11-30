import ctypes
import json
import os
import subprocess
from tkinter import *
from tkinter import messagebox
import threading
import darkdetect
import requests
from bs4 import BeautifulSoup
import sys
import re

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
SETTINGS_FILE = os.path.join(BASE_DIR, "settings.json")
TOR_DIR = os.path.join(BASE_DIR, "tor")
TOR_PATH = os.path.join(TOR_DIR, "tor.exe")
TORRC_PATH = os.path.join(TOR_DIR, "torrc")
SCANNER_PATH = os.path.join(BASE_DIR, "tor-relay-scanner-1.0.5.exe")
SITES_FILE = os.path.join(BASE_DIR, "tt.txt")
ICON_PATH = os.path.join(BASE_DIR, "unnamed.ico")

token = r'^[a-zA-Z0-9_\-\.\:\\\/\(\)\s]+$'


DARK_BG = "#2e2e2e"
DARK_FG = "white"
LIGHT_BG = "#f0f0f0"
LIGHT_FG = "black"
if getattr(sys, 'frozen', False):
    app_path = sys.executable
else:
    app_path = os.path.abspath(__file__)

def get_obfs4_bridges():
    url = "https://bridges.torproject.org/bridges/en?transport=obfs4"
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    }

    response = requests.get(url, headers=headers, timeout=15)
    response.raise_for_status()

    soup = BeautifulSoup(response.text, "html.parser")
    bridgelines_div = soup.find("div", id="bridgelines")

    if not bridgelines_div:
        return []

    raw_lines = bridgelines_div.get_text(separator="\n").splitlines()
    bridges = [line.strip() for line in raw_lines if line.strip().startswith("obfs4 ")]

    return bridges

def get_webtunnel_bridges():
    url = "https://bridges.torproject.org/bridges/en?transport=webtunnel"
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    }

    response = requests.get(url, headers=headers, timeout=15)
    response.raise_for_status()

    soup = BeautifulSoup(response.text, "html.parser")
    bridgelines_div = soup.find("div", id="bridgelines")

    if not bridgelines_div:
        return []

    raw_lines = bridgelines_div.get_text(separator="\n").splitlines()
    bridges2 = [line.strip() for line in raw_lines if line.strip().startswith("webtunnel ")]
    return bridges2

def get_bridges():
    bridges3 = []
    йцу = False
    process = subprocess.Popen(
        SCANNER_PATH,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        encoding="cp866",
        creationflags=subprocess.CREATE_NO_WINDOW
    )

    for line in process.stdout:
        if йцу:
            bridges3.append(line.strip())
        elif line.strip() == "The following relays are reachable this test attempt:" and not йцу:
            йцу = True

    process.wait()
    return bridges3

def load_config():
    default_cfg = {
        "whitelist": False,
        "dark_mode": darkdetect.isDark()
    }

    if not os.path.exists(SETTINGS_FILE):
        save_config(default_cfg)
        return default_cfg

    try:
        with open(SETTINGS_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return default_cfg

def save_config(cfg):
  with open(SETTINGS_FILE, "w", encoding="utf-8") as f:
    json.dump(cfg, f, indent=4, ensure_ascii=False)


config = load_config()
current_bg = DARK_BG if config.get("dark_mode") else LIGHT_BG
current_fg = DARK_FG if config.get("dark_mode") else LIGHT_FG

root = Tk()
root.geometry("350x300")
root.title("TOR обходник")
root.resizable(False, False)
root.config(bg=current_bg)

if os.path.exists(ICON_PATH):
  root.iconbitmap(default=ICON_PATH)

tor_process = None
is_visible = False
kernel32 = ctypes.WinDLL("kernel32")
user32 = ctypes.WinDLL("user32")

class SettingsWindow:

  def __init__(self, parent):
    self.config = load_config()
    self.window = Toplevel(parent)
    self.window.geometry("350x300")
    self.window.title("Настройки")
    self.check_var = IntVar(value=1 if self.config.get("whitelist") else 0)
    self.check_var2 = IntVar(value=1 if self.config.get("dark_mode") else 0)
    self.setup_ui()

  def save_settings(self):
    self.config["whitelist"] = bool(self.check_var.get())
    self.config["dark_mode"] = bool(self.check_var2.get())
    save_config(self.config)
    messagebox.showinfo(
        "Успех", "Настройки сохранены! Перезапустите программу и обход."
    )

  def setup_ui(self):
    bg = DARK_BG if self.config.get("dark_mode") else LIGHT_BG
    fg = DARK_FG if self.config.get("dark_mode") else LIGHT_FG
    self.window.config(bg=bg)

    Checkbutton(
        self.window,
        text="Белый список",
        variable=self.check_var,
        bg=bg,
        fg=fg,
        selectcolor=bg,
        activebackground=bg,
        activeforeground=fg,
    ).pack(pady=10)
    Checkbutton(
        self.window,
        text="Темная тема",
        variable=self.check_var2,
        bg=bg,
        fg=fg,
        selectcolor=bg,
        activebackground=bg,
        activeforeground=fg,
    ).pack(pady=10)
    Button(self.window, text="Сохранить", command=self.save_settings).pack(
        pady=10
    )
    Button(
        self.window,
        text="Открыть список сайтов",
        command=self.open_sites_file,
    ).pack(pady=5)

  def open_sites_file(self):
    if not os.path.exists(SITES_FILE):
      with open(SITES_FILE, "w", encoding="utf-8") as f:
        f.write("example.com\n")
    os.startfile(SITES_FILE)


def refresh_system_proxy():
  ctypes.windll.Wininet.InternetSetOptionW(0, 39, 0, 0)
  ctypes.windll.Wininet.InternetSetOptionW(0, 37, 0, 0)
def find_and_apply_bridges():
  def run_fetch():
    root.after(0, lambda: btn_scan.config(state=DISABLED))
    root.after(0, lambda: label2.config(text="Получение мостов...", fg="orange"))

    log_path = os.path.join(TOR_DIR, "tor.log")
    data_dir = os.path.join(TOR_DIR, "Data")
    pt_path = os.path.join(TOR_DIR, "pluggable_transports", "lyrebird.exe")
    os.makedirs(TOR_DIR, exist_ok=True)

    all_bridges = []
    try:
      all_bridges.extend(get_obfs4_bridges())
    except Exception as e:
      print(f"Ошибка получения obfs4: {e}")

    try:
      all_bridges.extend(get_webtunnel_bridges())
    except Exception as e:
      print(f"Ошибка получения webtunnel: {e}")
    try:
      all_bridges.extend(get_bridges())
    except Exception as e:
      print(f"Ошибка получения bridges: {e}")
    if not all_bridges:
      root.after(0, lambda: label2.config(text="Не удалось скачать мосты", fg="red"))
      root.after(0, lambda: btn_scan.config(state=NORMAL))
      return

    try:
      with open(TORRC_PATH, "w", encoding="utf-8") as torrc:
        torrc.write("HTTPTunnelPort 127.0.0.1:8118\n")
        torrc.write("SocksPort 127.0.0.1:9050\n")
        torrc.write(f'ClientTransportPlugin obfs4,webtunnel exec {pt_path}\n')
        torrc.write(f'Log notice file {log_path}\n')
        torrc.write("UseBridges 1\n")
        for b in all_bridges:
          torrc.write(f"Bridge {b}\n")

      root.after(0, lambda: label2.config(text=f"Мостов загружено: {len(all_bridges)}", fg="green"))
    except Exception as e:
      root.after(0, lambda: messagebox.showerror("Ошибка", f"Ошибка записи torrc: {e}"))
    finally:
      root.after(0, lambda: btn_scan.config(state=NORMAL))

  threading.Thread(target=run_fetch, daemon=True).start()


def enable_bypass():
    global tor_process
    if tor_process and tor_process.poll() is None:
        tor_process.terminate()

    if not os.path.exists(TORRC_PATH):
        messagebox.showerror("Ошибка", "Сначала найдите мосты (файл torrc не создан)!")
        return

    log_path = os.path.join(TOR_DIR, "tor.log")
    if os.path.exists(log_path):
        try:
            os.remove(log_path)
        except Exception:
            pass

    label2.config(text="Подключение Tor...", fg="orange")

    def start_tor():
        global tor_process
        tor_process = subprocess.Popen(
            [TOR_PATH, "-f", TORRC_PATH],
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            encoding="utf-8",
            errors="ignore",
            creationflags=subprocess.CREATE_NO_WINDOW,
            cwd=TOR_DIR,
        )

        while tor_process.poll() is None:
            if os.path.exists(log_path):
                try:
                    with open(log_path, "r", encoding="utf-8", errors="ignore") as f:
                        if "Bootstrapped 100%" in f.read():
                            if config['whitelist']:
                                PS1_FILE = os.path.join(BASE_DIR, "build_pac.ps1")
                                subprocess.run([
                                    "powershell",
                                    "-NoProfile",
                                    "-ExecutionPolicy", "Bypass",
                                    "-File", PS1_FILE
                                ], cwd=BASE_DIR, check=True)

                                proxy_bat = os.path.join(BASE_DIR, "ON.bat")
                                if os.path.exists(proxy_bat):
                                    os.startfile(proxy_bat)
                            else:
                                proxy_bat = os.path.join(BASE_DIR, "Proxy_ON.bat")
                                if os.path.exists(proxy_bat):
                                    os.startfile(proxy_bat)

                            root.after(0, lambda: label2.config(text="обход включен", fg="green"))
                            return
                except Exception:
                    pass

        err_output = tor_process.stdout.read() if tor_process.stdout else ""
        if err_output:
            with open(log_path, "w", encoding="utf-8") as f:
                f.write(err_output)

        root.after(0, lambda: label2.config(text="Ошибка Tor (жми F3)", fg="red"))

    threading.Thread(target=start_tor, daemon=True).start()


def toggle_console(event=None):
  global is_visible
  hWnd = kernel32.GetConsoleWindow()
  if hWnd:
    is_visible = not is_visible
    user32.ShowWindow(hWnd, 5 if is_visible else 0)


def show_logs(event=None):
  log_file = os.path.join(TOR_DIR, "tor.log")
  if os.path.exists(log_file):
    os.startfile(log_file)
  else:
    messagebox.showinfo("Инфо", "Лога нет. Сначала включи обход.")
def disable_bypass():
  global tor_process
  if config['whitelist']:
      proxy_bat = os.path.join(BASE_DIR, "OFF.bat")
      if os.path.exists(proxy_bat):
            os.startfile(proxy_bat)
  else:
      proxy_bat = os.path.join(BASE_DIR, "Proxy_OFF.bat")
      if os.path.exists(proxy_bat):
            os.startfile(proxy_bat)

  if tor_process and tor_process.poll() is None:
    tor_process.terminate()
    tor_process = None

  label2.config(text="обход выключен", fg="red")

def on_closing():
  if messagebox.askokcancel("Выход", "Выйти и выключить обход?"):
    disable_bypass()
    root.destroy()

label = Label(
    root,
    text="привет это обходник",
    font=("Arial", 15),
    bg=current_bg,
    fg=current_fg,
)
if os.path.getsize(TORRC_PATH) == 0:
    enable_bypass()
label.pack(pady=5)

label2 = Label(
    root, text="обход выключен", font=("Arial", 21), fg="red", bg=current_bg
)
label2.pack(pady=5)

btn_scan = Button(
    root,
    text="Найти рабочие мосты",
    command=find_and_apply_bridges,
    cursor="hand2",
    bg=current_bg,
    fg=current_fg,
    activebackground=DARK_BG,
    activeforeground=DARK_FG,
)
btn_scan.pack(pady=10, ipady=5)

btn_frame = Frame(root, bg=current_bg)
btn_frame.pack(pady=10)

btn = Button(
    btn_frame,
    text="Включение",
    command=enable_bypass,
    cursor="hand2",
    bg=current_bg,
    fg=current_fg,
    activebackground=DARK_BG,
    activeforeground=DARK_FG,
)
btn.pack(side=LEFT, padx=5, ipady=15, ipadx=10)

btn2 = Button(
    btn_frame,
    text="Выключение",
    command=disable_bypass,
    cursor="hand2",
    bg=current_bg,
    fg=current_fg,
    activebackground=DARK_BG,
    activeforeground=DARK_FG,
)
btn2.pack(side=RIGHT, padx=5, ipady=15, ipadx=10)

btn_settings = Button(
    root,
    text="Настройки",
    command=lambda: SettingsWindow(root),
    cursor="hand2",
    bg=current_bg,
    fg=current_fg,
    activebackground=DARK_BG,
    activeforeground=DARK_FG,
)
btn_settings.pack(pady=5)

Label(
    root,
    text="F3 - Логи | F4 - Показать консоль Python",
    font=("Arial", 8),
    fg="gray",
    bg=current_bg,
).pack(side=BOTTOM)

root.protocol("WM_DELETE_WINDOW", on_closing)
root.bind("<F3>", show_logs)
root.bind("<F4>", toggle_console)
print(os.path.abspath(__file__).lower())
if not re.match(token, app_path):
    if messagebox.askokcancel("Предупреждение", "У данной программы в пути есть Русские буквы или любые другие, но не Англилизкие буквы и стандартные символы, цифры. Из этого ТОР не будет работать. Вы уверены, что хотите запустить программу не по безопасному пути?"):
        pass
    else:
        root.destroy()
root.mainloop()
