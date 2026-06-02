#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import tkinter as tk
from tkinter import ttk, messagebox
from ip_calculator import calculate

class IPCalculatorGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Calculadora de Sub-rede IP - CJTECH")
        self.root.geometry("900x700")

        frame = ttk.Frame(root, padding=10)
        frame.pack(fill="both", expand=True)

        ttk.Label(frame, text="Endereço IP:").grid(row=0, column=0, sticky="w")
        self.ip_entry = ttk.Entry(frame, width=30)
        self.ip_entry.grid(row=0, column=1, padx=5, pady=5)

        ttk.Label(frame, text="Máscara ou CIDR:").grid(row=1, column=0, sticky="w")
        self.mask_entry = ttk.Entry(frame, width=30)
        self.mask_entry.grid(row=1, column=1, padx=5, pady=5)

        ttk.Button(frame, text="Calcular", command=self.calcular).grid(
            row=2, column=0, columnspan=2, pady=10
        )

        self.resultado = tk.Text(frame, height=30, width=100)
        self.resultado.grid(row=3, column=0, columnspan=3, pady=10)

    def calcular(self):
        try:
            dados = calculate(
                self.ip_entry.get().strip(),
                self.mask_entry.get().strip()
            )

            self.resultado.delete("1.0", tk.END)

            for k, v in dados.items():
                self.resultado.insert(tk.END, f"{k}: {v}\n")

        except Exception as e:
            messagebox.showerror("Erro", str(e))

root = tk.Tk()
app = IPCalculatorGUI(root)
root.mainloop()
