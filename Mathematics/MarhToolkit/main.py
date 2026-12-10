
import json
import tkinter as tk
from tkinter import ttk, messagebox

from algebra import calculate_algebra
from matrix import calculate_matrix
from limits import calculate_limit
from differentiation import calculate_derivative
from taylor_series import calculate_series
from differential_equation import calculate_exact

HISTORY_FILE = "history.json"

# Tab name: (function, {field: example value}, buttons)
MODULES = {
    "Algebra": (calculate_algebra, {
        "Expression": "x**2 - 5*x + 6"
    }, ["Factor", "Simplify", "Solve"]),

    "Matrix": (calculate_matrix,
               {
                   "Matrix A": "[[1, 2], [3, 4]]",
                   "Matrix B": "[[5, 6], [7, 8]]"
               },
               ["Add", "Subtract", "Multiply", "Determinant",
                "Inverse", "Transpose", "Trace", "Eigenvalues"]),

    "Limits": (calculate_limit,
               {
                   "f(x)": "(x**2 - 1)/(x - 1)",
                   "x approaches": "1"
               },
               ["Calculate"]),

    "Differentiation": (calculate_derivative,
                        {
                            "f(x)": "x**4 + 2*x**3",
                            "Order": "3"
                        },
                        ["Calculate"]),

    "Taylor Series": (calculate_series,
                      {
                          "f(x)": "exp(x)",
                          "Point": "0",
                          "Order": "5"
                      },
                      ["Calculate"]),

    "Differential Eq.": (calculate_exact,
                         {
                             "M(x, y)": "2*x*y + 3",
                             "N(x, y)": "x**2 + 4*y"
                         },
                         ["Check and Solve"]),
}

try:
    with open(HISTORY_FILE, encoding="utf-8") as file:
        history = json.load(file)
except (OSError, ValueError):
    history = []


def show(box, text):
    box.config(state="normal")
    box.delete("1.0", "end")
    box.insert("end", text)
    box.config(state="disabled")


def calculate(name, operation, entries):
    function = MODULES[name][0]
    values = [entry.get().strip() for entry in entries.values()]

    # Matrix B is optional for single-matrix operations.
    required = values[:1] if name == "Matrix" else values

    if not all(required):
        messagebox.showwarning(
            "Missing Input",
            "Fill in the required fields."
        )
        return

    # Only Algebra and Matrix need to know which button was pressed.
    args = [operation, *values] if name in ("Algebra", "Matrix") else values

    try:
        answer = str(function(*args))
    except ValueError as error:
        messagebox.showerror(f"{name} Error", str(error))
        return

    show(result, answer)

    history.append({
        "module": name,
        "input": "; ".join(values),
        "operation": operation,
        "result": answer
    })

    try:
        with open(HISTORY_FILE, "w", encoding="utf-8") as file:
            json.dump(history, file, indent=4)
    except OSError:
        messagebox.showwarning(
            "History",
            "Could not save history."
        )


def copy_result():
    root.clipboard_clear()
    root.clipboard_append(result.get("1.0", "end-1c"))


def clear(entries):
    for entry in entries.values():
        entry.delete(0, "end")

    show(result, "")


def show_history():
    window = tk.Toplevel(root)
    window.title("History")

    box = tk.Text(window, wrap="word")
    box.pack(fill="both", expand=True, padx=10, pady=10)

    lines = [
        f"{h['module']} | {h['operation']}\n"
        f"Input: {h['input']}\n\n"
        f"Result: {h['result']}\n\n"
        for h in history
    ]

    show(box, "\n".join(lines) or "No history yet.")


root = tk.Tk()
root.title("Math Toolkit 1.0")
root.geometry("750x500")

tabs = ttk.Notebook(root)
tabs.pack(fill="x", padx=10, pady=10)

for name, (_, fields, operations) in MODULES.items():
    tab = ttk.Frame(tabs, padding=10)
    tabs.add(tab, text=name)
    tab.columnconfigure(1, weight=1)

    entries = {}

    for row, (label, example) in enumerate(fields.items()):
        ttk.Label(tab, text=label).grid(
            row=row, column=0, sticky="w", padx=5
        )

        entries[label] = ttk.Entry(tab)
        entries[label].insert(0, example)
        entries[label].grid(
            row=row, column=1, sticky="ew", pady=3
        )

    buttons = ttk.Frame(tab)
    buttons.grid(
        row=len(fields), column=0, columnspan=2, pady=(10, 0)
    )

    for i, operation in enumerate(operations):
        ttk.Button(
            buttons,
            text=operation,
            command=lambda n=name, o=operation, e=entries:
                calculate(n, o, e)
        ).grid(row=i // 4, column=i % 4, padx=3, pady=3)

    ttk.Button(
        buttons,
        text="Clear",
        command=lambda e=entries: clear(e)
    ).grid(row=2, column=0, columnspan=4, pady=3)


bottom = ttk.Frame(root)
bottom.pack(side="bottom", pady=(0, 10))

ttk.Button(
    bottom,
    text="Copy Result",
    command=copy_result
).pack(side="left", padx=5)

ttk.Button(
    bottom,
    text="History",
    command=show_history
).pack(side="left", padx=5)

result = tk.Text(
    root,
    height=8,
    wrap="word",
    state="disabled"
)

result.pack(
    fill="both",
    expand=True,
    padx=10,
    pady=(0, 10)
)

root.mainloop()
