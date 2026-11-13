import threading
import subprocess
import os
import ctypes
from tkinter import *
import json
import darkdetect
from tkinter import ttk, messagebox

darkdetect.theme()

root = Tk()
root.geometry("350x300")
root.title("TOR обходник")
root.resizable(False, False)
class SettingsWindow:
    def __init__(self, parent):
        self.settings_file = 'settings.json'
        self.config = self.load_config()

        self.window = Toplevel(parent)
        self.window.geometry("350x300")
        self.window.title("Настройки")
        
        self.check_var = IntVar(value=1 if self.config.get('whitelist') else 0)
        self.check_var2 = IntVar(value=1 if self.config.get('dark_mode') else 0)

        self.setup_ui()

    def load_config(self):
        try:
            with open(self.settings_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        except:
            return {"whitelist": False, "dark_mode": False, "is_enabled": False}

    def save_settings(self):
        self.config['whitelist'] = bool(self.check_var.get())
        self.config['dark_mode'] = bool(self.check_var2.get())
        
        with open(self.settings_file, 'w', encoding='utf-8') as f:
            json.dump(self.config, f, indent=4, ensure_ascii=False)
        
        messagebox.showinfo("Успех", "Настройки сохранены! Перезапустите обход.")

    def setup_ui(self):
        bg = '#2e2e2e' if self.config.get('dark_mode') else '#f0f0f0'
        fg = 'white' if self.config.get('dark_mode') else 'black'
        self.window.config(bg=bg)

        # Добавлены параметры activebackground и activeforeground
        Checkbutton(self.window, text="Белый список", variable=self.check_var, bg=bg, fg=fg, selectcolor=bg, activebackground=bg, activeforeground=fg).pack(pady=10)
        Checkbutton(self.window, text="Темная тема", variable=self.check_var2, bg=bg, fg=fg, selectcolor=bg, activebackground=bg, activeforeground=fg).pack(pady=10)
        
        Button(self.window, text="Сохранить", command=self.save_settings).pack(pady=10)
        Button(self.window, text="Открыть список сайтов", command=lambda: os.system("notepad tt.txt")).pack(pady=5)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
TOR_PATH = os.path.join(BASE_DIR, 'tor', 'tor.exe')
torrc_path = os.path.join(BASE_DIR, 'tor', 'torrc')
PROXY_ON_BAT = os.path.join(BASE_DIR, 'Proxy_ON.bat')
PROXY_OFF_BAT = os.path.join(BASE_DIR, 'Proxy_OFF.bat')
SCANNER_PATH = os.path.join(BASE_DIR, 'tor-relay-scanner-1.0.5.exe')
DARK_BG = '#2e2e2e'
DARK_FG = 'white'
LIGHT_BG = '#f0f0f0'
LIGHT_FG = 'black'

with open('settings.json', 'r', encoding='utf-8') as f:
    config = json.load(f)

if config['1']:
    config["1"] = False
    config["dark_mode"] = darkdetect.isDark()


if config['dark_mode']:
    current_bg = DARK_BG
    current_fg = DARK_FG
else:
    current_bg = LIGHT_BG
    current_fg = LIGHT_FG

with open('settings.json', 'w', encoding='utf-8') as f:
    json.dump(config, f, ensure_ascii=False, indent=4)

def dark_mode():
    if config['dark_mode']:
        current_bg = DARK_BG
        current_fg = DARK_FG
    else:
        current_bg = LIGHT_BG
        current_fg = LIGHT_FG

root.config(bg=current_bg)

kernel32 = ctypes.WinDLL('kernel32')
user32 = ctypes.WinDLL('user32')
tor_process = None
is_visible = False

root.iconbitmap(default="unnamed.ico")

label = Label(text="привет это обдхадник", font=("Arial", 15), bg=current_bg, fg=current_fg)
label.pack(pady=5)
label2 = Label(text="обход выключен", font=("Arial", 21), fg="red", bg=current_bg)
label2.pack(pady=5)
def open_settings():
    SettingsWindow(root)

def generate_pac():

    try:
        with open('settings.json', 'r') as f:
            settings = json.load(f)
    except:
        settings = {"whitelist": True}

    if not settings.get("whitelist", True):
        pac_content = 'function FindProxyForURL(url, host) { return "PROXY 127.0.0.1:10808"; }'
    else:
        # Читаем сайты из tt.txt
        sites = []
        if os.path.exists('tt.txt'):
            with open('tt.txt', 'r') as f:
                sites = [line.strip() for line in f if line.strip()]
        
        # Формируем условия для PAC
        conditions = " || ".join([f'shExpMatch(host, "*{site}*")' for site in sites])
        if not conditions: conditions = "false"
        
        pac_content = f'''
        function FindProxyForURL(url, host) {{
            if ({conditions}) {{
                return "PROXY 127.0.0.1:10808";
            }}
            return "DIRECT";
        }}
        '''
    
    with open('proxy.pac', 'w', encoding='utf-8') as f:
        f.write(pac_content)

def find_and_apply_bridges():
    def run_scanner():
        btn_scan.config(state=DISABLED)
        label2.config(text="Поиск мостов...", fg="orange")
        
        bridges_output = os.path.join(BASE_DIR, 'tor', 'found_bridges.txt')
        torrc_path = os.path.join(BASE_DIR, 'tor', 'torrc')
        
        if not os.path.exists(os.path.join(BASE_DIR, 'tor')):
            os.makedirs(os.path.join(BASE_DIR, 'tor'))

        try:
            
            subprocess.run([SCANNER_PATH, "-g", "5", "-o", bridges_output], creationflags=0x08000000)
            
            if os.path.exists(bridges_output):
                with open(bridges_output, 'r') as f:
                    bridges = f.read().strip()
                if bridges:
                    with open(torrc_path, 'w') as torrc:
                        # Убедитесь, что эти строки присутствуют для Reber/HTTP Tunneling
                        torrc.write("HTTPSProxy 127.0.0.1:10808\n")
                        torrc.write("Socks5Proxy 127.0.0.1:10808\n")
                        torrc.write("HTTPTunnelPort 8118\n") # Это решит ошибку про HTTP протокол
                        torrc.write("UseBridges 1\n")
                        torrc.write(bridges)
                else:
                    label2.config(text="Не найдено", fg="red")
            else:
                label2.config(text="Ошибка сканера", fg="red")
        except Exception as e:
            messagebox.showerror("Ошибка", f"Ошибка: {e}")
        finally:
            btn_scan.config(state=NORMAL)
    threading.Thread(target=run_scanner, daemon=True).start()

style = ttk.Style()
if config['dark_mode']:
    style.configure("TButton",
                    font=("Arial", 10),
                    background="#232323", 
                    foreground="white",    
                    bordercolor="#282828"
                    )
    style.map("TButton",
              background=[('active', "#151515")] 
              )
else:
    style.configure("TButton",
                    font=("Arial", 10),
                    background=LIGHT_BG,
                    foreground=LIGHT_FG
                    )
    style.map("TButton",
              background=[('active', '#e1e1e1')]
              )

def click_button():
    global tor_process
    try:
        generate_pac()
        
        pac_path = "file:///" + os.path.abspath("proxy.pac").replace("\\", "/")
        
        subprocess.run(['reg', 'add', 'HKCU\\Software\\Microsoft\\Windows\\CurrentVersion\\Internet Settings', '/v', 'AutoConfigURL', '/t', 'REG_SZ', '/d', pac_path, '/f'], creationflags=0x08000000)
        subprocess.run(['reg', 'add', 'HKCU\\Software\\Microsoft\\Windows\\CurrentVersion\\Internet Settings', '/v', 'ProxyEnable', '/t', 'REG_DWORD', '/d', '0', '/f'], creationflags=0x08000000)
        
        
        ctypes.windll.Wininet.InternetSetOptionW(0, 39, 0, 0) 
        ctypes.windll.Wininet.InternetSetOptionW(0, 37, 0, 0) 
        if tor_process is None or tor_process.poll() is not None:
            tor_process = subprocess.Popen(
                [TOR_PATH, "-f", torrc_path, "--Log", "notice file tor.log"], 
                creationflags=0x08000000, 
                cwd=os.path.join(BASE_DIR, 'tor')
            )
        
        label2.config(text="обход включен", fg="green")
    except Exception as e:
        messagebox.showerror("Ошибка", f"Не удалось запустить: {e}")

def click_button2():

    subprocess.run(['reg', 'delete', 'HKCU\\Software\\Microsoft\\Windows\\CurrentVersion\\Internet Settings', '/v', 'AutoConfigURL', '/f'], creationflags=0x08000000)
    subprocess.run(['reg', 'add', 'HKCU\\Software\\Microsoft\\Windows\\CurrentVersion\\Internet Settings', '/v', 'ProxyEnable', '/t', 'REG_DWORD', '/d', '0', '/f'], creationflags=0x08000000)
    
    
    ctypes.windll.Wininet.InternetSetOptionW(0, 39, 0, 0)
    ctypes.windll.Wininet.InternetSetOptionW(0, 37, 0, 0)
    
    label2.config(text="обход выключен", fg="red")



def toggle_console(event=None):
    global is_visible
    hWnd = kernel32.GetConsoleWindow()
    if hWnd:
        is_visible = not is_visible
        user32.ShowWindow(hWnd, 5 if is_visible else 0)

def show_logs(event=None):
    log_file = os.path.join(BASE_DIR, 'tor', 'tor.log')
    if os.path.exists(log_file):
        os.startfile(log_file)
    else:
        messagebox.showinfo("Инфо", "Лога нет. Сначала включи обход.")

def on_closing():
    if messagebox.askokcancel("Выход", "Выйти и выключить обход?"):
        subprocess.run([PROXY_OFF_BAT], shell=True, creationflags=0x08000000)
        if tor_process:
            tor_process.terminate()
        root.destroy()


root.protocol("WM_DELETE_WINDOW", on_closing)
root.bind("<F3>", show_logs)
root.bind("<F4>", toggle_console)




btn_scan = Button(text="Найти рабочие мосты", command=find_and_apply_bridges, cursor="hand2",
                  bg=current_bg, fg=current_fg, activebackground=DARK_BG, activeforeground=DARK_FG)
btn_scan.pack(pady=10, ipady=5)

btn_frame = Frame(root, bg=current_bg)
btn_frame.pack(pady=10)

btn = Button(btn_frame, text="Включение", command=click_button, cursor="hand2",
             bg=current_bg, fg=current_fg, activebackground=DARK_BG, activeforeground=DARK_FG)
btn.pack(side='left', padx=5, ipady=15, ipadx=10)

btn2 = Button(btn_frame, text="Выключение", command=click_button2, cursor="hand2",
              bg=current_bg, fg=current_fg, activebackground=DARK_BG, activeforeground=DARK_FG)
btn2.pack(side='right', padx=5, ipady=15, ipadx=10)
btn_settings = Button(root, text="Настройки", command=open_settings, cursor="hand2",bg=current_bg, fg=current_fg, activebackground=DARK_BG, activeforeground=DARK_FG)
btn_settings.pack(pady=5)


Label(text="F3 - Логи | F4 - Показать консоль Python", font=("Arial", 8), fg="gray", bg=current_bg).pack(side="bottom")


root.mainloop()
