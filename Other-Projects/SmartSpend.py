from tkinter import *
from tkinter import ttk, messagebox
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import json

# ==========================================
# 1. APPLICATION SETTINGS
# ==========================================

root = Tk()
root.title("SmartSpend - Student Expense Tracker")
root.geometry("1100x700")
root.minsize(850, 550)

BG = "#F4F6FA"
SIDEBAR = "#172554"
PRIMARY = "#2563EB"
WHITE = "#FFFFFF"
TEXT = "#1E293B"
GREEN = "#16A34A"
RED = "#DC2626"

root.configure(bg=BG)

# ==========================================
# 2. BACKEND - JSON STORAGE
# ==========================================

FILE_NAME = "expenses.json"


def load_expenses():
    try:
        with open(FILE_NAME, "r") as file:
            data = json.load(file)

            if isinstance(data, list):
                return data

            return []

    except FileNotFoundError:
        return []

    except json.JSONDecodeError:
        messagebox.showerror(
            "Storage Error",
            "The expense file contains invalid JSON."
        )
        return []


def save_expenses(expenses):
    try:
        with open(FILE_NAME, "w") as file:
            json.dump(expenses, file, indent=4)
        return True

    except OSError:
        messagebox.showerror(
            "Storage Error",
            "Could not save expenses."
        )
        return False


# ==========================================
# 3. BACKEND - EXPENSE OPERATIONS
# ==========================================

def add_expense(expenses, category, amount):
    record = {
        "category": category,
        "amount": amount
    }

    expenses.append(record)

    if not save_expenses(expenses):
        expenses.pop()
        return False

    return True


def edit_expense(expenses, index, category, amount):
    if 0 <= index < len(expenses):

        old_record = expenses[index].copy()

        expenses[index]["category"] = category
        expenses[index]["amount"] = amount

        if not save_expenses(expenses):
            expenses[index] = old_record
            return False

        return True

    return False


def delete_expense(expenses, index):
    if 0 <= index < len(expenses):

        deleted_record = expenses.pop(index)

        if not save_expenses(expenses):
            expenses.insert(index, deleted_record)
            return False

        return True

    return False


def calculate_summary(expenses):
    category_totals = {}
    grand_total = 0

    for expense in expenses:
        category = expense["category"]
        amount = expense["amount"]

        if category in category_totals:
            category_totals[category] += amount
        else:
            category_totals[category] = amount

        grand_total += amount

    return category_totals, grand_total


# Load saved expenses when application starts
expenses = load_expenses()


# ==========================================
# 4. MAIN APPLICATION LAYOUT
# ==========================================

sidebar = Frame(root, bg=SIDEBAR, width=220)
sidebar.pack(side=LEFT, fill=Y)
sidebar.pack_propagate(False)

main_area = Frame(root, bg=BG)
main_area.pack(side=RIGHT, fill=BOTH, expand=True)

# analytics_frame=Frame(main_area,bg="#1E293B")
# analytics_frame.pack()


def clear_screen():
    for widget in main_area.winfo_children():
        widget.destroy()


def create_heading(title):
    Label(
        main_area,
        text=title,
        font=("Arial", 25, "bold"),
        bg=BG,
        fg=TEXT
    ).pack(anchor="w", padx=30, pady=25)


# ==========================================
# 5. DASHBOARD
# ==========================================

def show_dashboard():
    clear_screen()

    create_heading("Dashboard")

    category_totals, grand_total = calculate_summary(expenses)

    cards = Frame(main_area, bg=BG)
    cards.pack(fill=X, padx=30, pady=10)

    # Total spending card
    card1 = Frame(cards, bg=WHITE, padx=25, pady=20)
    card1.pack(side=LEFT, fill=BOTH, expand=True, padx=5)

    Label(
        card1,
        text="Total Spending",
        bg=WHITE,
        fg=TEXT,
        font=("Arial", 13)
    ).pack(anchor="w")

    Label(
        card1,
        text=f"Rs. {grand_total:.2f}",
        bg=WHITE,
        fg=PRIMARY,
        font=("Arial", 23, "bold")
    ).pack(anchor="w", pady=10)

    # Expense count card
    card2 = Frame(cards, bg=WHITE, padx=25, pady=20)
    card2.pack(side=LEFT, fill=BOTH, expand=True, padx=5)

    Label(
        card2,
        text="Total Expenses",
        bg=WHITE,
        fg=TEXT,
        font=("Arial", 13)
    ).pack(anchor="w")

    Label(
        card2,
        text=str(len(expenses)),
        bg=WHITE,
        fg=GREEN,
        font=("Arial", 23, "bold")
    ).pack(anchor="w", pady=10)

    # Category summary
    Label(
        main_area,
        text="Category-wise Summary",
        font=("Arial", 18, "bold"),
        bg=BG,
        fg=TEXT
    ).pack(anchor="w", padx=35, pady=25)

    for category, amount in category_totals.items():
        Label(
            main_area,
            text=f"{category} : Rs. {amount:.2f}",
            font=("Arial", 13),
            bg=BG,
            fg=TEXT
        ).pack(anchor="w", padx=40, pady=5)


# ==========================================
# 6. ADD EXPENSE SCREEN
# ==========================================

def show_add_expense():
    clear_screen()

    create_heading("Add New Expense")

    form = Frame(main_area, bg=WHITE, padx=30, pady=25)
    form.pack(anchor="nw", padx=30, pady=10)

    Label(
        form,
        text="Select Category",
        bg=WHITE,
        font=("Arial", 12)
    ).pack(anchor="w", pady=8)

    category_var = StringVar()

    category_box = ttk.Combobox(
        form,
        textvariable=category_var,
        values=[
            "Food",
            "Travel",
            "Study",
            "Shopping",
            "Entertainment",
            "Other"
        ],
        state="readonly",
        width=30
    )
    category_box.pack(anchor="w", pady=5)

    Label(
        form,
        text="Enter Amount",
        bg=WHITE,
        font=("Arial", 12)
    ).pack(anchor="w", pady=8)

    amount_entry = Entry(form, width=33, font=("Arial", 12))
    amount_entry.pack(anchor="w", pady=5)

    def save_new_expense():

        category = category_var.get()

        if not category:
            messagebox.showerror(
                "Error",
                "Please select a category."
            )
            return

        try:
            amount = float(amount_entry.get())

            if amount <= 0:
                raise ValueError

        except ValueError:
            messagebox.showerror(
                "Error",
                "Please enter a valid positive amount."
            )
            return

        success = add_expense(
            expenses,
            category,
            amount
        )

        if success:
            messagebox.showinfo(
                "Success",
                "Expense saved successfully!"
            )

            category_var.set("")
            amount_entry.delete(0, END)

    Button(
        form,
        text="Add Expense",
        bg=PRIMARY,
        fg=WHITE,
        font=("Arial", 12, "bold"),
        relief=FLAT,
        command=save_new_expense
    ).pack(anchor="w", pady=20)


# ==========================================
# 7. ALL EXPENSES SCREEN
# ==========================================

def show_all_expenses():
    clear_screen()

    create_heading("All Expenses")

    table_frame = Frame(main_area, bg=BG)
    table_frame.pack(fill=BOTH, expand=True, padx=30, pady=5)

    table = ttk.Treeview(
        table_frame,
        columns=("No", "Category", "Amount"),
        show="headings",
        height=10
    )

    table.heading("No", text="No.")
    table.heading("Category", text="Category")
    table.heading("Amount", text="Amount")

    table.column("No", width=60, anchor=CENTER)
    table.column("Category", width=180)
    table.column("Amount", width=150)

    table.pack(fill=BOTH, expand=True)

    # Display records
    def display_expenses():

        for row in table.get_children():
            table.delete(row)

        for index, expense in enumerate(expenses, start=0):
            table.insert(
                "",
                END,
                iid=str(index),
                values=(
                    index + 1,
                    expense["category"],
                    f'{expense["amount"]:.2f}'
                )
            )

    display_expenses()

    # Edit form
    edit_frame = Frame(main_area, bg=WHITE, padx=20, pady=15)
    edit_frame.pack(fill=X, padx=30, pady=15)

    Label(
        edit_frame,
        text="Edit Selected Expense",
        bg=WHITE,
        font=("Arial", 14, "bold")
    ).pack(anchor="w", pady=5)

    category_var = StringVar()

    category_box = ttk.Combobox(
        edit_frame,
        textvariable=category_var,
        values=[
            "Food", "Travel", "Study",
            "Shopping", "Entertainment", "Other"
        ],
        state="readonly",
        width=22
    )
    category_box.pack(anchor="w", pady=5)

    amount_entry = Entry(edit_frame, width=25)
    amount_entry.pack(anchor="w", pady=5)

    # Select table row
    def select_expense(event):

        selected = table.selection()

        if selected:
            index = int(selected[0])
            expense = expenses[index]

            category_var.set(expense["category"])

            amount_entry.delete(0, END)
            amount_entry.insert(
                0,
                str(expense["amount"])
            )

    table.bind("<<TreeviewSelect>>", select_expense)

    # Update selected record
    def update_selected():

        selected = table.selection()

        if not selected:
            messagebox.showwarning(
                "Warning",
                "Please select an expense."
            )
            return

        category = category_var.get()

        try:
            amount = float(amount_entry.get())

            if not category or amount <= 0:
                raise ValueError

        except ValueError:
            messagebox.showerror(
                "Error",
                "Enter a valid category and positive amount."
            )
            return

        index = int(selected[0])

        success = edit_expense(
            expenses,
            index,
            category,
            amount
        )

        if success:
            messagebox.showinfo(
                "Success",
                "Expense updated!"
            )
            show_all_expenses()

    # Delete selected record
    def delete_selected():

        selected = table.selection()

        if not selected:
            messagebox.showwarning(
                "Warning",
                "Please select an expense."
            )
            return

        index = int(selected[0])

        confirm = messagebox.askyesno(
            "Confirm Delete",
            "Are you sure you want to delete this expense?"
        )

        if confirm:
            success = delete_expense(expenses, index)

            if success:
                messagebox.showinfo(
                    "Success",
                    "Expense deleted!"
                )
                show_all_expenses()

    buttons = Frame(edit_frame, bg=WHITE)
    buttons.pack(anchor="w", pady=12)

    Button(
        buttons,
        text="Update Expense",
        bg=PRIMARY,
        fg=WHITE,
        relief=FLAT,
        command=update_selected
    ).pack(side=LEFT, padx=5)

    Button(
        buttons,
        text="Delete Expense",
        bg=RED,
        fg=WHITE,
        relief=FLAT,
        command=delete_selected
    ).pack(side=LEFT, padx=5)


# ==========================================
# 8. ANALYTICS SCREEN
# ==========================================

def show_analytics():
    clear_screen()

    create_heading("Spending Analytics")

    category_totals, grand_total = calculate_summary(expenses)

    table = ttk.Treeview(
        main_area,
        columns=("Category", "Amount", "Percentage"),
        show="headings"
    )

    table.heading("Category", text="Category")
    table.heading("Amount", text="Amount")
    table.heading("Percentage", text="Spending %")

    table.pack(fill=BOTH, expand=True, padx=30, pady=20)

    for category, amount in category_totals.items():

        percentage = (
            amount / grand_total * 100
            if grand_total > 0 else 0
        )

        table.insert(
            "",
            END,
            values=(
                category,
                f"Rs. {amount:.2f}",
                f"{percentage:.1f}%"
            )
        )
    analytics_frame=Frame(main_area,bg="#1E293B")
    analytics_frame.pack(expand=True,fill="both")
    graph_frame=Frame(analytics_frame,bg="#1E293B")
    graph_frame.pack(fill="both",expand=True,padx=20,pady=10)
    categories=list(category_totals.keys())
    amounts=list(category_totals.values())
    fig=Figure(figsize=(5,4),dpi=100)
    ax=fig.add_subplot(111)
    ax.pie(amounts,labels=categories,autopct="%1.1f%%",startangle=90)
    ax.set_title("Category-wise Expenses")
    canvas=FigureCanvasTkAgg(fig,master=graph_frame)
    canvas.draw()
    canvas.get_tk_widget().pack(fill="both",expand=True)
# ==========================================
# 9. SIDEBAR NAVIGATION
# ==========================================

Label(
    sidebar,
    text="SmartSpend",
    font=("Arial", 22, "bold"),
    bg=SIDEBAR,
    fg=WHITE
).pack(pady=35)

navigation = [
    ("Dashboard", show_dashboard),
    ("Add Expense", show_add_expense),
    ("All Expenses", show_all_expenses),
    ("Analytics", show_analytics)
]

for name, function in navigation:

    Button(
        sidebar,
        text=name,
        font=("Arial", 12),
        bg=SIDEBAR,
        fg=WHITE,
        activebackground=PRIMARY,
        activeforeground=WHITE,
        relief=FLAT,
        anchor="w",
        padx=25,
        pady=13,
        command=function
    ).pack(fill=X, padx=10, pady=5)


# ==========================================
# 10. START APPLICATION
# ==========================================

show_dashboard()

root.mainloop()