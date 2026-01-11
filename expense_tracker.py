import sqlite3
from datetime import datetime
import tkinter as tk
from tkinter import messagebox, ttk

DB_NAME = "expenses.db"


def connect_db():
    return sqlite3.connect(DB_NAME)


def create_table():
    conn = connect_db()
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS expenses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            amount REAL NOT NULL,
            category TEXT NOT NULL,
            payment_method TEXT,
            note TEXT,
            date TEXT NOT NULL
        )
    """)
    conn.commit()
    conn.close()


# ---------------- GUI FUNCTIONS ----------------

def add_expense():
    try:
        amount = float(amount_entry.get())
        category = category_entry.get()
        payment = payment_entry.get()
        note = note_entry.get()
        date = date_entry.get()

        if date.strip() == "":
            date = datetime.now().strftime("%Y-%m-%d")

        conn = connect_db()
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO expenses (amount, category, payment_method, note, date)
            VALUES (?, ?, ?, ?, ?)
        """, (amount, category, payment, note, date))
        conn.commit()
        conn.close()

        messagebox.showinfo("Success", "Expense Added Successfully ✅")
        clear_fields()
        view_expenses()

    except ValueError:
        messagebox.showerror("Error", "Please enter a valid amount!")


def view_expenses():
    for row in tree.get_children():
        tree.delete(row)

    conn = connect_db()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM expenses ORDER BY date DESC")
    rows = cursor.fetchall()
    conn.close()

    for row in rows:
        tree.insert("", tk.END, values=row)


def delete_expense():
    selected = tree.selection()
    if not selected:
        messagebox.showwarning("Warning", "Select an expense to delete")
        return

    expense_id = tree.item(selected[0])["values"][0]

    conn = connect_db()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM expenses WHERE id = ?", (expense_id,))
    conn.commit()
    conn.close()

    messagebox.showinfo("Deleted", "Expense Deleted 🗑️")
    view_expenses()


def monthly_summary():
    month = month_entry.get()

    conn = connect_db()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT category, SUM(amount)
        FROM expenses
        WHERE date LIKE ?
        GROUP BY category
    """, (f"{month}%",))
    rows = cursor.fetchall()
    conn.close()

    if not rows:
        messagebox.showinfo("Summary", "No data for this month")
        return

    summary = ""
    total = 0
    for cat, amt in rows:
        summary += f"{cat}: ₹{amt}\n"
        total += amt

    summary += f"\nTotal Spending: ₹{total}"
    messagebox.showinfo("Monthly Summary 📊", summary)


def clear_fields():
    amount_entry.delete(0, tk.END)
    category_entry.delete(0, tk.END)
    payment_entry.delete(0, tk.END)
    note_entry.delete(0, tk.END)
    date_entry.delete(0, tk.END)


# ---------------- GUI DESIGN ----------------

root = tk.Tk()
root.title("Daily Expense Tracker")
root.geometry("850x550")
root.config(bg="#f4f6f7")

title = tk.Label(root, text="💰 Daily Expense Tracker", font=("Arial", 20, "bold"), bg="#f4f6f7")
title.pack(pady=10)

frame = tk.Frame(root, bg="#f4f6f7")
frame.pack(pady=10)

tk.Label(frame, text="Amount").grid(row=0, column=0)
amount_entry = tk.Entry(frame)
amount_entry.grid(row=0, column=1)

tk.Label(frame, text="Category").grid(row=0, column=2)
category_entry = tk.Entry(frame)
category_entry.grid(row=0, column=3)

tk.Label(frame, text="Payment").grid(row=1, column=0)
payment_entry = tk.Entry(frame)
payment_entry.grid(row=1, column=1)

tk.Label(frame, text="Note").grid(row=1, column=2)
note_entry = tk.Entry(frame)
note_entry.grid(row=1, column=3)

tk.Label(frame, text="Date (YYYY-MM-DD)").grid(row=2, column=0)
date_entry = tk.Entry(frame)
date_entry.grid(row=2, column=1)

tk.Button(frame, text="Add Expense", command=add_expense, bg="#2ecc71").grid(row=2, column=3)

# ---------------- TABLE ----------------

columns = ("ID", "Amount", "Category", "Payment", "Note", "Date")
tree = ttk.Treeview(root, columns=columns, show="headings")
for col in columns:
    tree.heading(col, text=col)
    tree.column(col, width=120)

tree.pack(pady=15, fill=tk.BOTH, expand=True)

# ---------------- ACTION BUTTONS ----------------

bottom = tk.Frame(root, bg="#f4f6f7")
bottom.pack(pady=10)

tk.Button(bottom, text="Delete Selected", command=delete_expense, bg="#e74c3c").grid(row=0, column=0, padx=5)

tk.Label(bottom, text="Month (YYYY-MM)").grid(row=0, column=1)
month_entry = tk.Entry(bottom)
month_entry.grid(row=0, column=2)

tk.Button(bottom, text="Monthly Summary", command=monthly_summary, bg="#3498db").grid(row=0, column=3, padx=5)

create_table()
view_expenses()
root.mainloop()
