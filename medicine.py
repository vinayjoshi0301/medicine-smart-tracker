import sqlite3
from datetime import datetime
import hashlib
import tkinter as tk
from tkinter import messagebox, ttk
from tkcalendar import Calendar
import matplotlib.pyplot as plt
from collections import defaultdict
from PIL import Image, ImageTk

DB_NAME = "medicine_tracker.db"


#  DATABASE
def init_db():

    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()

    # USERS
    cur.execute("""
        CREATE TABLE IF NOT EXISTS users(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE,
            password TEXT
        )
    """)

    # MEDICINES
    cur.execute("""
        CREATE TABLE IF NOT EXISTS medicines(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user TEXT,
            name TEXT,
            dose TEXT,
            time TEXT
        )
    """)

    # LOGS
    cur.execute("""
        CREATE TABLE IF NOT EXISTS logs(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user TEXT,
            med_id INTEGER,
            taken_time TEXT,
            status TEXT
        )
    """)

    conn.commit()
    conn.close()


# SECURITY 
def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()


# APP
class App:

    def __init__(self, root):

        self.root = root
        self.root.title("Medicine Tracker Pro")
        self.root.geometry("1000x620")

        self.user = None

        self.login_screen()

    # CLEAR SCREEN
    def clear(self):

        for widget in self.root.winfo_children():
            widget.destroy()

    # LOGIN SCREEN 
    def login_screen(self):

        self.clear()

        try:
            img = Image.open(
                r"C:\Users\vinay\Pictures\Screenshots\Screenshot 2026-05-12 224235.png"
            )

            img = img.resize((1000, 620))

            self.bg = ImageTk.PhotoImage(img)

            bg_label = tk.Label(self.root, image=self.bg)
            bg_label.place(x=0, y=0, relwidth=1, relheight=1)

        except:
            self.root.configure(bg="lightblue")

        frame = tk.Frame(self.root, bg="white")
        frame.place(relx=0.5, rely=0.5, anchor="center",
                    width=350, height=300)

        tk.Label(
            frame,
            text="Medicine Tracker",
            font=("Arial", 20, "bold"),
            bg="white"
        ).pack(pady=20)

        self.username = ttk.Entry(frame)
        self.username.pack(pady=10)

        self.password = ttk.Entry(frame, show="*")
        self.password.pack(pady=10)

        ttk.Button(
            frame,
            text="Login",
            command=self.login
        ).pack(pady=10)

        ttk.Button(
            frame,
            text="Register",
            command=self.register
        ).pack()

    # LOGIN
    def login(self):

        u = self.username.get()
        p = hash_password(self.password.get())

        conn = sqlite3.connect(DB_NAME)
        cur = conn.cursor()

        cur.execute(
            "SELECT * FROM users WHERE username=? AND password=?",
            (u, p)
        )

        if cur.fetchone():

            self.user = u

            self.dashboard()

        else:
            messagebox.showerror("Error", "Invalid Login")

        conn.close()

    # REGISTER
    def register(self):

        u = self.username.get()
        p = hash_password(self.password.get())

        conn = sqlite3.connect(DB_NAME)
        cur = conn.cursor()

        try:

            cur.execute(
                "INSERT INTO users VALUES(NULL, ?, ?)",
                (u, p)
            )

            conn.commit()

            messagebox.showinfo(
                "Success",
                "Registered Successfully!"
            )

        except:
            messagebox.showerror(
                "Error",
                "User Already Exists"
            )

        conn.close()

    # DASHBOARD
    def dashboard(self):

        self.clear()

        try:
            img = Image.open(
                r"C:\Users\vinay\Pictures\Screenshots\Screenshot 2026-05-12 223935.png"
            )

            img = img.resize((1000, 620))

            self.bg2 = ImageTk.PhotoImage(img)

            bg_label = tk.Label(self.root, image=self.bg2)
            bg_label.place(x=0, y=0, relwidth=1, relheight=1)

        except:
            self.root.configure(bg="white")

        frame = tk.Frame(self.root, bg="white")

        frame.place(
            relx=0.5,
            rely=0.5,
            anchor="center",
            width=400,
            height=500
        )

        ttk.Label(
            frame,
            text=f"Welcome {self.user}",
            font=("Arial", 18)
        ).pack(pady=20)

        ttk.Button(
            frame,
            text="Medicines (Manage)",
            command=self.medicine_screen
        ).pack(fill="x", padx=40, pady=10)

        ttk.Button(
            frame,
            text="Mark Today's Dose",
            command=self.mark_today
        ).pack(fill="x", padx=40, pady=10)

        ttk.Button(
            frame,
            text="Calendar View",
            command=self.calendar_view
        ).pack(fill="x", padx=40, pady=10)

        ttk.Button(
            frame,
            text="Graph Report",
            command=self.show_graph
        ).pack(fill="x", padx=40, pady=10)

        ttk.Button(
            frame,
            text="Reports",
            command=self.show_reports
        ).pack(fill="x", padx=40, pady=10)

        ttk.Button(
            frame,
            text="Health Status",
            command=self.health_status
        ).pack(fill="x", padx=40, pady=10)

        ttk.Button(
            frame,
            text="Logout",
            command=self.login_screen
        ).pack(fill="x", padx=40, pady=20)

    # MEDICINE SCREEN
    def medicine_screen(self):

        self.clear()

        ttk.Label(
            self.root,
            text="Your Medicines",
            font=("Arial", 15)
        ).pack(pady=10)

        columns = ("ID", "Name", "Dose", "Time")

        tree = ttk.Treeview(
            self.root,
            columns=columns,
            show="headings"
        )

        for col in columns:
            tree.heading(col, text=col)

        tree.pack(fill="both", expand=True, padx=20, pady=20)

        conn = sqlite3.connect(DB_NAME)
        cur = conn.cursor()

        cur.execute(
            "SELECT id, name, dose, time FROM medicines WHERE user=?",
            (self.user,)
        )

        for row in cur.fetchall():
            tree.insert("", tk.END, values=row)

        conn.close()

        btn_frame = ttk.Frame(self.root)
        btn_frame.pack(pady=10)

        ttk.Button(
            btn_frame,
            text="Add",
            command=self.add_med
        ).grid(row=0, column=0, padx=10)

        ttk.Button(
            btn_frame,
            text="Delete",
            command=lambda: self.delete_med(tree)
        ).grid(row=0, column=1, padx=10)

        ttk.Button(
            btn_frame,
            text="Back",
            command=self.dashboard
        ).grid(row=0, column=2, padx=10)

    # ADD MEDICINE
    def add_med(self):

        win = tk.Toplevel(self.root)

        win.title("Add Medicine")

        win.geometry("400x250")

        ttk.Label(win, text="Medicine Name").grid(
            row=0, column=0, padx=10, pady=10
        )

        name = ttk.Entry(win)
        name.grid(row=0, column=1)

        ttk.Label(win, text="Dose").grid(
            row=1, column=0, padx=10, pady=10
        )

        dose = ttk.Entry(win)
        dose.grid(row=1, column=1)

        ttk.Label(win, text="Time (HH:MM)").grid(
            row=2, column=0, padx=10, pady=10
        )

        time_entry = ttk.Entry(win)
        time_entry.grid(row=2, column=1)

        def save():

            if not name.get() or not dose.get() or not time_entry.get():

                messagebox.showerror(
                    "Error",
                    "All fields required"
                )

                return

            try:
                datetime.strptime(time_entry.get(), "%H:%M")

            except:
                messagebox.showerror(
                    "Error",
                    "Invalid Time Format"
                )

                return

            conn = sqlite3.connect(DB_NAME)
            cur = conn.cursor()

            cur.execute(
                "INSERT INTO medicines VALUES(NULL, ?, ?, ?, ?)",
                (
                    self.user,
                    name.get(),
                    dose.get(),
                    time_entry.get()
                )
            )

            conn.commit()
            conn.close()

            win.destroy()

            self.medicine_screen()

        ttk.Button(
            win,
            text="Save",
            command=save
        ).grid(row=3, column=0, columnspan=2, pady=20)

    # DELETE
    def delete_med(self, tree):

        selected = tree.focus()

        if not selected:
            return

        med_id = tree.item(selected)["values"][0]

        conn = sqlite3.connect(DB_NAME)
        cur = conn.cursor()

        cur.execute(
            "DELETE FROM medicines WHERE id=?",
            (med_id,)
        )

        conn.commit()
        conn.close()

        self.medicine_screen()

    # MARK TODAY
    def mark_today(self):

        win = tk.Toplevel(self.root)

        win.title("Mark Today's Dose")

        conn = sqlite3.connect(DB_NAME)
        cur = conn.cursor()

        cur.execute(
            "SELECT id, name FROM medicines WHERE user=?",
            (self.user,)
        )

        meds = cur.fetchall()

        conn.close()

        today = datetime.now().strftime("%Y-%m-%d")

        for m in meds:

            med_id = m[0]
            med_name = m[1]

            ttk.Label(
                win,
                text=med_name,
                font=("Arial", 12, "bold")
            ).pack(pady=5)

            ttk.Button(
                win,
                text="Taken",
                command=lambda mid=med_id:
                self.save_log(mid, "Taken", today)
            ).pack(pady=2)

            ttk.Button(
                win,
                text="Missed",
                command=lambda mid=med_id:
                self.save_log(mid, "Missed", today)
            ).pack(pady=2)

    # SAVE LOG
    def save_log(self, med_id, status, today):

        conn = sqlite3.connect(DB_NAME)
        cur = conn.cursor()

        cur.execute(
            """
            SELECT * FROM logs
            WHERE user=? AND med_id=? AND DATE(taken_time)=?
            """,
            (
                self.user,
                med_id,
                today
            )
        )

        already = cur.fetchone()

        if already:

            messagebox.showwarning(
                "Already Marked",
                "Today's dose already marked"
            )

            conn.close()

            return

        cur.execute(
            "INSERT INTO logs VALUES(NULL, ?, ?, ?, ?)",
            (
                self.user,
                med_id,
                datetime.now(),
                status
            )
        )

        conn.commit()
        conn.close()

        messagebox.showinfo(
            "Saved",
            "Dose marked successfully"
        )

    # CALENDAR 
    def calendar_view(self):

        win = tk.Toplevel(self.root)

        win.title("Calendar")

        cal = Calendar(win)

        cal.pack(pady=20)

    # GRAPH 
    def show_graph(self):

        conn = sqlite3.connect(DB_NAME)
        cur = conn.cursor()

        cur.execute(
            "SELECT taken_time, status FROM logs WHERE user=?",
            (self.user,)
        )

        logs = cur.fetchall()

        conn.close()

        if not logs:

            messagebox.showinfo(
                "Graph",
                "No data available"
            )

            return

        taken = defaultdict(int)
        missed = defaultdict(int)

        for t, s in logs:

            day = str(t)[:10]

            if s == "Taken":
                taken[day] += 1

            else:
                missed[day] += 1

        days = sorted(set(taken) | set(missed))

        taken_values = [taken[d] for d in days]
        missed_values = [missed[d] for d in days]

        plt.figure(figsize=(8, 5))

        plt.plot(
            days,
            taken_values,
            marker='o',
            label="Taken"
        )

        plt.plot(
            days,
            missed_values,
            marker='x',
            label="Missed"
        )

        plt.title("Medicine Report")

        plt.xlabel("Date")

        plt.ylabel("Count")

        plt.legend()

        plt.grid(True)

        plt.xticks(rotation=45)

        plt.tight_layout()

        plt.show()

    #  REPORT
    def show_reports(self):

        conn = sqlite3.connect(DB_NAME)
        cur = conn.cursor()

        cur.execute(
            "SELECT COUNT(*) FROM medicines WHERE user=?",
            (self.user,)
        )

        total_meds = cur.fetchone()[0]

        cur.execute(
            "SELECT COUNT(*) FROM logs WHERE user=?",
            (self.user,)
        )

        total_logs = cur.fetchone()[0]

        cur.execute(
            "SELECT COUNT(*) FROM logs WHERE user=? AND status='Taken'",
            (self.user,)
        )

        taken = cur.fetchone()[0]

        cur.execute(
            "SELECT COUNT(*) FROM logs WHERE user=? AND status='Missed'",
            (self.user,)
        )

        missed = cur.fetchone()[0]

        conn.close()

        messagebox.showinfo(
            "Report",
            f"Medicines: {total_meds}\n"
            f"Logs: {total_logs}\n"
            f"Taken: {taken}\n"
            f"Missed: {missed}"
        )

    # HEALTH STATUS
    def health_status(self):

        conn = sqlite3.connect(DB_NAME)
        cur = conn.cursor()

        cur.execute(
            "SELECT COUNT(*) FROM logs WHERE user=? AND status='Taken'",
            (self.user,)
        )

        taken = cur.fetchone()[0]

        cur.execute(
            "SELECT COUNT(*) FROM logs WHERE user=? AND status='Missed'",
            (self.user,)
        )

        missed = cur.fetchone()[0]

        conn.close()

        total = taken + missed

        if total == 0:

            messagebox.showinfo(
                "Health",
                "No Data"
            )

            return

        score = (taken / total) * 100

        if score >= 90:
            status = "Excellent"

        elif score >= 70:
            status = "Good"

        elif score >= 50:
            status = "Average"

        else:
            status = "Needs Improvement"

        messagebox.showinfo(
            "Health Status",
            f"{score:.2f}% - {status}"
        )


# RUN 
if __name__ == "__main__":

    init_db()

    root = tk.Tk()

    app = App(root)

    root.mainloop()