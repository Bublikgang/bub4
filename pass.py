import tkinter as tk
from tkinter import ttk, messagebox
import random
import string
import json
import os

# --- Конфигурация ---
HISTORY_FILE = "data/history.json"
MIN_LENGTH = 4
MAX_LENGTH = 32

class PasswordGeneratorApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Генератор случайных паролей")
        self.root.geometry("600x450")
        self.root.resizable(False, False)

        # Загрузка истории при запуске
        self.password_history = self.load_history()

        # Создание виджетов (интерфейса)
        self.create_widgets()
        # Обновление таблицы истории на экране
        self.update_history_table()

    # --- Работа с данными (JSON) ---
    def load_history(self):
        """Загружает историю паролей из файла JSON."""
        if not os.path.exists(HISTORY_FILE):
            return []
        try:
            with open(HISTORY_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except (json.JSONDecodeError, FileNotFoundError):
            return []

    def save_history(self):
        """Сохраняет историю паролей в файл JSON."""
        os.makedirs(os.path.dirname(HISTORY_FILE), exist_ok=True)
        with open(HISTORY_FILE, "w", encoding="utf-8") as f:
            json.dump(self.password_history, f, indent=4)

    # --- Создание графического интерфейса ---
    def create_widgets(self):
        # Рамка для настроек генерации
        settings_frame = tk.LabelFrame(self.root, text="Настройки пароля", padx=10, pady=10)
        settings_frame.pack(pady=10, fill="x")

        # Ползунок для выбора длины пароля
        tk.Label(settings_frame, text="Длина:").grid(row=0, column=0, sticky="e", pady=5)
        self.length_var = tk.IntVar(value=12)
        self.length_slider = tk.Scale(
            settings_frame,
            from_=MIN_LENGTH,
            to=MAX_LENGTH,
            orient=tk.HORIZONTAL,
            length=250,
            variable=self.length_var,
            showvalue=False,
            command=lambda x: self.length_display.config(state="normal") or self.length_display.delete(0, tk.END) or self.length_display.insert(0, self.length_var.get()) or self.length_display.config(state="readonly")
        )
        self.length_slider.grid(row=0, column=1, pady=5)

        # Поле для отображения текущего значения длины
        self.length_display = tk.Entry(settings_frame, width=5, justify="center", state="readonly")
        self.length_display.grid(row=0, column=2, padx=5)

        # Чекбоксы для выбора типов символов
        self.use_digits = tk.BooleanVar(value=True)
        self.use_letters = tk.BooleanVar(value=True)
        self.use_punct = tk.BooleanVar(value=True)

        tk.Checkbutton(settings_frame, text="Цифры", variable=self.use_digits).grid(row=1, column=1, sticky="w")
        tk.Checkbutton(settings_frame, text="Буквы", variable=self.use_letters).grid(row=2, column=1, sticky="w")
        tk.Checkbutton(settings_frame, text="Спецсимволы", variable=self.use_punct).grid(row=3, column=1, sticky="w")

        # Кнопка генерации пароля
        tk.Button(self.root, text="Сгенерировать пароль", command=self.generate_password).pack(pady=15)

        # Поле для вывода сгенерированного пароля
        self.password_entry = tk.Entry(self.root, font=('Arial', 12), width=40)
        self.password_entry.pack(pady=10)

         # Рамка для истории паролей
         history_frame = tk.LabelFrame(self.root, text="История", padx=5, pady=5)
         history_frame.pack(padx=10, pady=(0, 10), fill="both", expand=True)
         
         # Таблица (Treeview) для отображения истории
         columns = ("#1", "#2")
         self.history_tree = ttk.Treeview(history_frame, columns=columns, show="headings", height=12)
         
         self.history_tree.heading("#1", text="Пароль")
         self.history_tree.heading("#2", text="Длина")
         
         self.history_tree.column("#1", width=400)
         self.history_tree.column("#2", width=50)
         
         self.history_tree.pack(fill="both", expand=True)
         
         # Кнопка очистки истории
         tk.Button(history_frame, text="Очистить историю", command=self.clear_history).pack(pady=5)

    # --- Логика генерации и работы с историей ---
    def generate_password(self):
         length = self.length_var.get()
         
         # Валидация длины (дополнительная проверка)
         if not (MIN_LENGTH <= length <= MAX_LENGTH):
             messagebox.showerror("Ошибка ввода", f"Длина пароля должна быть от {MIN_LENGTH} до {MAX_LENGTH} символов.")
             return

         # Сбор пула символов на основе выбора пользователя
         chars = ""
         if self.use_digits.get():
             chars += string.digits
         if self.use_letters.get():
             chars += string.ascii_letters  # a-z и A-Z
         if self.use_punct.get():
             chars += string.punctuation

         if not chars:
             messagebox.showerror("Ошибка ввода", "Пожалуйста, выберите хотя бы один тип символов.")
             return

         # Генерация пароля
         password = ''.join(random.choices(chars, k=length))
         
         # Отображение в интерфейсе и сохранение в историю
         self.password_entry.delete(0, tk.END)
         self.password_entry.insert(0, password)
         
         record = {"password": password, "length": length}
         self.password_history.append(record)
         
         # Ограничение истории до 20 последних записей (опционально)
         if len(self.password_history) > 20:
             self.password_history.pop(0)
             
         self.save_history()
         self.update_history_table()

    def update_history_table(self):
         """Обновляет данные в таблице истории."""
          for item in self.history_tree.get_children():
              self.history_tree.delete(item)
          
          for record in reversed(self.password_history):
              self.history_tree.insert("", "end", values=(record["password"], record["length"]))
          
          # Добавляем функционал: клик по строке вставляет пароль в поле ввода
          def on_tree_click(event):
              selected_item = self.history_tree.selection()
              if selected_item:
                  values = self.history_tree.item(selected_item)['values']
                  password = values[0]
                  self.password_entry.delete(0, tk.END)
                  self.password_entry.insert(0, password)
          self.history_tree.bind("<ButtonRelease-1>", on_tree_click)

    def clear_history(self):
          """Очищает всю историю паролей."""
          if messagebox.askyesno("Подтверждение", "Вы уверены, что хотите очистить всю историю?"):
              self.password_history.clear()
              self.save_history()
              self.update_history_table()
              messagebox.showinfo("Готово", "История успешно очищена.")


# --- Точка входа в программу ---
if __name__ == "__main__":
    root = tk.Tk()
    app = PasswordGeneratorApp(root)
    root.mainloop()
