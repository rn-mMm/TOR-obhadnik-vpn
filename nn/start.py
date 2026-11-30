from tkinter import *
from tkinter import ttk, messagebox, IntVar, Checkbutton
import ctypes
import time
import json

import subprocess
import os

root = Tk()
OFFON = "обход выключен"
root.geometry("350x300")
root.title("8 вареник ВПН (TOR обходник)")

try:

    with open('settings.json', 'r', encoding='utf-8') as f:
        config = json.load(f)
except FileNotFoundError:
    config = {'whitelist': False, 'dark_mode': False}

DARK_BG = '#2e2e2e'
DARK_FG = 'white'
LIGHT_BG = '#f0f0f0'
LIGHT_FG = 'black'
check_var = IntVar(value=1 if config.get('whitelist') else 0)
check_var2 = IntVar(value=1 if config.get('dark_mode') else 0)
check_var = IntVar(value=1 if config['whitelist'] else 0)
check_var2 = IntVar(value=1 if config['dark_mode'] else 0)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
TOR_PATH = os.path.join(BASE_DIR, 'tor/tor.exe')
PROXY_ON_BAT = os.path.join(BASE_DIR, 'Proxy_ON.bat')
PROXY_OFF_BAT = os.path.join(BASE_DIR, 'Proxy_OFF.bat')
SCANNER_PATH = os.path.join(BASE_DIR, 'tor-relay-scanner-1.0.5.exe')

SW_HIDE = 0
SW_SHOW = 5

kernel32 = ctypes.WinDLL('kernel32')
user32 = ctypes.WinDLL('user32')

tor_process = None
is_visible = False

root.resizable(False, False)
root.iconbitmap(default="unnamed.ico")

if config['dark_mode']:
    current_bg = DARK_BG
    current_fg = DARK_FG
else:
    current_bg = LIGHT_BG
    current_fg = LIGHT_FG

root.config(bg=current_bg)

label = Label(text="привет это обдхадник", bg=current_bg, fg=current_fg, font=("Arial", 15))
label.pack()
label2 = Label(text=OFFON, bg=current_bg, font=("Arial", 21))
label2.pack()
label2.config(fg="red")


def toggle_console():
    global is_visible

    hWnd = kernel32.GetConsoleWindow()

    if hWnd:
        if is_visible:
            user32.ShowWindow(hWnd, SW_HIDE)
            is_visible = False
        else:
            user32.ShowWindow(hWnd, SW_SHOW)
            is_visible = True


def find_and_apply_bridges():
    label2.config(text="Поиск мостов...", fg="orange")
    root.update()

    bridges_output = os.path.join(BASE_DIR, 'tor', 'found_bridges.txt')
    torrc_path = os.path.join(BASE_DIR, 'tor', 'torrc')

    if not os.path.exists(os.path.join(BASE_DIR, 'tor')):
        os.makedirs(os.path.join(BASE_DIR, 'tor'))

    try:
        # Запуск сканера скрыто
        # Параметры: -g 5 (5 мостов), -o (выходной файл)
        subprocess.run([SCANNER_PATH, "-g", "5", "-o", bridges_output], creationflags=0x08000000)

        if os.path.exists(bridges_output):
            with open(bridges_output, 'r') as f:
                bridges = f.read().strip()

            if bridges:
                with open(torrc_path, 'w') as torrc:
                    torrc.write("SocksPort 127.0.0.1:9050\n")
                    torrc.write("UseBridges 1\n")
                    torrc.write(bridges)

                label2.config(text="Мосты готовы!", fg="blue")
                messagebox.showinfo("Успех", "Мосты найдены. Жми 'Включение'")
            else:
                label2.config(text="Не найдено", fg="red")
        else:
            label2.config(text="Ошибка сканера", fg="red")
    except Exception as e:
        messagebox.showerror("Ошибка", f"Не удалось запустить сканер: {e}")


def click_button():
    global tor_process
    try:
        subprocess.run([PROXY_ON_BAT], shell=True, creationflags=0x08000000)
        if tor_process is None or tor_process.poll() is not None:
            # Запускаем Tor и просим его писать лог в файл для F3
            tor_process = subprocess.Popen([TOR_PATH, "--Log", "notice file tor.log"], creationflags=0x08000000,
                                           cwd=os.path.join(BASE_DIR, 'tor'))

        label2.config(text="обход включен", fg="green")
        print("\033[32mобход включен\033[0m")
    except Exception as e:
        messagebox.showerror("Ошибка", f"Не удалось запустить: {e}")


def click_button2():
    subprocess.run([PROXY_OFF_BAT], shell=True, creationflags=0x08000000)
    label2.config(text="обход выключен", fg="red")
    print("\033[31mобход выключен\033[0m")


def click_button3():
    os.startfile('settingsgui.py')


def on_closing():
    if messagebox.askokcancel("Выход", "Вы хотите выйти?"):
        subprocess.run([PROXY_OFF_BAT], shell=True, creationflags=0x08000000)
        if tor_process is not None:
            tor_process.terminate()
        root.destroy()


root.protocol("WM_DELETE_WINDOW", on_closing)
style = ttk.Style()
style.configure("TButton", font=("Arial", 12))


def show_logs(event=None):
    log_file = os.path.join(BASE_DIR, 'tor', 'tor.log')
    if os.path.exists(log_file):
        os.system(f"notepad.exe {log_file}")
    else:
        messagebox.showinfo("Инфо", "обходник не запущен запустите тор")


root.bind("<F3>", show_logs)
root.bind("<F4>", toggle_console)

style = ttk.Style()
style.configure("TButton", bg=current_bg, fg=current_fg, font=("Arial", 10))

btn_scan = Button(text="Найти рабочие мосты", bg=current_bg, fg=current_fg, command=find_and_apply_bridges,
                  cursor="hand2")
btn_scan.pack(pady=10, ipady=5)

btn_frame = Frame(root, bg=current_bg)
btn_frame.pack(pady=10)

btn = Button(btn_frame, text="Включение", bg=current_bg, fg=current_fg, command=click_button, cursor="hand2")
btn.pack(side='left', padx=5, ipady=15, ipadx=10)

btn2 = Button(btn_frame, text="Выключение", bg=current_bg, fg=current_fg, command=click_button2, cursor="hand2")
btn2.pack(side='right', padx=5, ipady=15, ipadx=10)

btn_settings = Button(root, text="Настройки", command=click_button3, cursor="hand2", bg=current_bg, fg=current_fg)
btn_settings.pack(pady=5)

Label(text="F3 - Логи | F4 - Показать консоль Python", bg=current_bg, font=("Arial", 8), fg="gray").pack(side="bottom")

label.pack(pady=10)

root.mainloop()