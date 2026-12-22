import threading
import tkinter as tk
from tkinter import messagebox, ttk
import requests

CURRENCIES = ["USD", "EUR", "RUB", "GBP", "JPY", "CNY", "KZT"]

class CurrencyConverterApp:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("Конвертер валют")
        self.root.geometry("360x240")
        self.root.resizable(False, False)

        ttk.Label(root, text="Сумма:").pack(pady=(15, 2))
        self.amount_entry = ttk.Entry(root, width=25)
        self.amount_entry.insert(0, "100")
        self.amount_entry.pack()

        frame = ttk.Frame(root)
        frame.pack(pady=10)

        self.from_var = tk.StringVar(value="USD")
        self.to_var = tk.StringVar(value="EUR")

        ttk.Combobox(frame, textvariable=self.from_var, values=CURRENCIES, width=8, state="readonly").grid(row=0, column=0, padx=5)
        ttk.Label(frame, text="->").grid(row=0, column=1, padx=5)
        ttk.Combobox(frame, textvariable=self.to_var, values=CURRENCIES, width=8, state="readonly").grid(row=0, column=2, padx=5)

        self.convert_btn = ttk.Button(root, text="Конвертировать", command=self.start_conversion)
        self.convert_btn.pack(pady=10)

        self.result_label = ttk.Label(root, text="", font=("Segoe UI", 11, "bold"))
        self.result_label.pack(pady=10)

    def start_conversion(self):
        try:
            amount = float(self.amount_entry.get().replace(",", "."))
        except ValueError:
            messagebox.showerror("Ошибка", "Введите корректное число.")
            return

        self.convert_btn.config(state="disabled")
        self.result_label.config(text="Загрузка курса...")
        thread = threading.Thread(
            target=self.fetch_and_convert,
            args=(amount, self.from_var.get(), self.to_var.get()),
            daemon=True,
        )
        thread.start()

    def fetch_and_convert(self, amount: float, src: str, dst: str):
        try:
            url = f"https://open.er-api.com/v6/latest/{src}"
            response = requests.get(url, timeout=10)
            response.raise_for_status()
            data = response.json()
            rate = data["rates"][dst]
            converted = amount * rate
            text = f"{amount:.2f} {src} = {converted:.2f} {dst}"
            self.root.after(0, lambda: self.result_label.config(text=text))
        except Exception as e:
            self.root.after(0, lambda: messagebox.showerror("Ошибка сети", str(e)))
            self.root.after(0, lambda: self.result_label.config(text=""))
        finally:
            self.root.after(0, lambda: self.convert_btn.config(state="normal"))

if __name__ == "__main__":
    root = tk.Tk()
    CurrencyConverterApp(root)
    root.mainloop()