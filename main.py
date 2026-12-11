import tkinter as tk
from tkinter import messagebox

from repository import TransactionRepository
from finance_service import FinanceService
from app import AppFinanzas


def main() -> None:
    root = tk.Tk()
    try:
        service = FinanceService(TransactionRepository())
    except RuntimeError as e:
        messagebox.showerror(
            "Gestor Financiero",
            f"No se pudo abrir la base de datos.\n\n{e}",
        )
        root.destroy()
        return
    AppFinanzas(root, service)
    root.mainloop()


if __name__ == "__main__":
    main()