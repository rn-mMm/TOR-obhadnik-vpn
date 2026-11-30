from tkinter import *
from tkinter import ttk, messagebox, IntVar, Checkbutton
import json
import ctypes
import time


root = Tk()
root.geometry("350x300")
root.title("228 обход настройки ")
root.resizable(False, False)
root.iconbitmap(default="../unnamed.ico")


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

if config['dark_mode']:
    current_bg = DARK_BG
    current_fg = DARK_FG
else:
    current_bg = LIGHT_BG
    current_fg = LIGHT_FG

root.config(bg=current_bg)

kernel32 = ctypes.WinDLL('kernel32')
user32 = ctypes.WinDLL('user32')
hWnd = kernel32.GetConsoleWindow()
if hWnd:
    if is_visible:
        user32.ShowWindow(hWnd, SW_HIDE)
        is_visible = False
    else:
        user32.ShowWindow(hWnd, SW_SHOW)
        is_visible = True
def save_settings():
    # Обновляем словарь перед сохранением
    config['whitelist'] = bool(check_var.get())
    config['dark_mode'] = bool(check_var2.get())
    
    with open('settings.json', 'w', encoding='utf-8') as f:
        json.dump(config, f, indent=4, ensure_ascii=False)
    dark_mode()
    print("Настройки сохранены!")
    messagebox.showinfo("Успех", "Настройки сохранены! Перезапустите обход. мне лень годить")



def dark_mode():
    if config['dark_mode']:
        current_bg = DARK_BG
        current_fg = DARK_FG
    else:
        current_bg = LIGHT_BG
        current_fg = LIGHT_FG
    root.config(bg=current_bg)

    checkbutton.config(bg=current_bg, fg=current_fg, selectcolor=current_bg)
    checkbutton2.config(bg=current_bg, fg=current_fg, selectcolor=current_bg)
    save_btn.config(bg=current_bg, fg=current_fg)
    btn.config(bg=current_bg, fg=current_fg)

def opentt():
    open('tt.txt', 'r', encoding='utf-8')

checkbutton = Checkbutton(root, text="Белый список", variable=check_var,
                          bg=current_bg, fg=current_fg, selectcolor=current_bg if config.get('dark_mode') else 'white')
checkbutton.pack(pady=20)

checkbutton2 = Checkbutton(root, text="Темная тема", variable=check_var2, 
                           bg=current_bg, fg=current_fg, selectcolor=current_bg if config.get('dark_mode') else 'white')
checkbutton2.pack(pady=20)

save_btn = Button(root, text="Сохранить настройки", command=save_settings, bg=current_bg, fg=current_fg)
save_btn.pack(pady=10)

btn = Button(root, text="открыть список", command=opentt, bg=current_bg, fg=current_fg)
btn.pack(pady=10)
root.mainloop()
