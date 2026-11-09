from tkinter import *
from tkinter import ttk, messagebox
import ctypes
import time

import subprocess
import os
root = Tk()
OFFON = "обход выключен"
root.geometry("350x300")
root.title("228 обход")

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
TOR_PATH = os.path.join(BASE_DIR, '../tor', 'tor.exe')
PROXY_ON_BAT = os.path.join(BASE_DIR, '../Proxy_ON.bat')
PROXY_OFF_BAT = os.path.join(BASE_DIR, '../Proxy_OFF.bat')
SCANNER_PATH = os.path.join(BASE_DIR, '../tor-relay-scanner-1.0.2.exe')

SW_HIDE = 0
SW_SHOW = 5

kernel32 = ctypes.WinDLL('kernel32')
user32 = ctypes.WinDLL('user32')

tor_process = None
is_visible = False

root.resizable(False, False)
root.iconbitmap(default="../unnamed.ico")

label = Label(text="привет это обдхадник", font=("Arial", 15)) 
label.pack() 
label2 = Label(text=OFFON, font=("Arial", 21))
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
            tor_process = subprocess.Popen([TOR_PATH, "--Log", "notice file tor.log"], creationflags=0x08000000, cwd=os.path.join(BASE_DIR, 'tor'))
        
        label2.config(text="обход включен", fg="green")
        print("\033[32mобход включен\033[0m")
    except Exception as e:
        messagebox.showerror("Ошибка", f"Не удалось запустить: {e}")

def click_button2():
    subprocess.run([PROXY_OFF_BAT], shell=True, creationflags=0x08000000)
    label2.config(text="обход выключен", fg="red")
    print("\033[31mобход выключен\033[0m")
    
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
style.configure("TButton", font=("Arial", 10))

btn_scan = ttk.Button(text="Найти рабочие мосты", command=find_and_apply_bridges, cursor="hand2")
btn_scan.pack(pady=10, ipady=5)

btn_frame = Frame(root)
btn_frame.pack(pady=10)

btn = ttk.Button(btn_frame, text="Включение", command=click_button, cursor="hand2")
btn.pack(side='left', padx=5, ipady=15, ipadx=10)

btn2 = ttk.Button(btn_frame, text="Выключение", command=click_button2, cursor="hand2")
btn2.pack(side='right', padx=5, ipady=15, ipadx=10)

Label(text="F3 - Логи | F4 - Показать консоль Python", font=("Arial", 8), fg="gray").pack(side="bottom")

label.pack(pady=10) 

root.mainloop()