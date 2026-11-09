from tkinter import *
from tkinter import ttk, messagebox
import json
import os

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
