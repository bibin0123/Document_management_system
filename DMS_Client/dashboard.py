import tkinter as tk
from tkinter import messagebox


class Dashboard:

    def __init__(self, user):

        self.user = user

        self.root = tk.Tk()
        self.root.title("Document Management System")
        self.root.geometry("1000x600")
        self.root.configure(bg="white")

        self.create_ui()

        self.root.mainloop()

    def create_ui(self):

        # Header
        header = tk.Frame(self.root, bg="#1565C0", height=60)
        header.pack(fill="x")

        tk.Label(
            header,
            text="Document Management System",
            bg="#1565C0",
            fg="white",
            font=("Segoe UI", 18, "bold")
        ).pack(side="left", padx=15, pady=15)

        tk.Label(
            header,
            text=f"Welcome : {self.user['full_name']}",
            bg="#1565C0",
            fg="white",
            font=("Segoe UI", 11)
        ).pack(side="right", padx=20)

        # Left Menu
        menu = tk.Frame(self.root, bg="#EEEEEE", width=220)
        menu.pack(side="left", fill="y")
        menu.pack_propagate(False)

        tk.Button(
            menu,
            text="Dashboard",
            width=22,
            height=2,
            command=self.show_dashboard
        ).pack(pady=10)

        tk.Button(
            menu,
            text="Documents",
            width=22,
            height=2,
            command=self.documents
        ).pack(pady=5)

        tk.Button(
            menu,
            text="Categories",
            width=22,
            height=2,
            command=self.categories
        ).pack(pady=5)

        tk.Button(
            menu,
            text="Settings",
            width=22,
            height=2,
            command=self.settings
        ).pack(pady=5)

        tk.Button(
            menu,
            text="Logout",
            width=22,
            height=2,
            bg="red",
            fg="white",
            command=self.logout
        ).pack(side="bottom", pady=20)

        # Content Area
        self.content = tk.Frame(self.root, bg="white")
        self.content.pack(side="right", fill="both", expand=True)

        self.show_dashboard()

    def clear_content(self):

        for widget in self.content.winfo_children():
            widget.destroy()

    def show_dashboard(self):

        self.clear_content()

        tk.Label(
            self.content,
            text="Dashboard",
            font=("Segoe UI", 20, "bold"),
            bg="white"
        ).pack(pady=20)

        cards = tk.Frame(self.content, bg="white")
        cards.pack(pady=20)

        # Default counts
        doc_count = "0"
        cat_count = "0"
        mapped_count = "0"
        uploaded_count = "0"

        try:
            from api import api
            res = api.get_dashboard_stats()
            if res and res.get("success"):
                stats = res.get("stats", {})
                doc_count = str(stats.get("documents", 0))
                cat_count = str(stats.get("categories", 0))
                mapped_count = str(stats.get("mapped_files", 0))
                uploaded_count = str(stats.get("uploaded_files", 0))
        except Exception as e:
            print("Error fetching dashboard stats:", e)

        self.card(cards, "Documents", doc_count, 0, 0)
        self.card(cards, "Categories", cat_count, 0, 1)
        self.card(cards, "Mapped Files", mapped_count, 1, 0)
        self.card(cards, "Uploaded Files", uploaded_count, 1, 1)


    def card(self, parent, title, value, row, column):

        frame = tk.Frame(
            parent,
            bg="#F5F5F5",
            bd=1,
            relief="solid",
            width=220,
            height=120
        )

        frame.grid(row=row, column=column, padx=20, pady=20)
        frame.grid_propagate(False)

        tk.Label(
            frame,
            text=title,
            bg="#F5F5F5",
            font=("Segoe UI", 12, "bold")
        ).pack(pady=(20, 5))

        tk.Label(
            frame,
            text=value,
            bg="#F5F5F5",
            fg="#1565C0",
            font=("Segoe UI", 24, "bold")
        ).pack()

    def documents(self):

        self.clear_content()

        try:
            from documents import DocumentsFrame

            DocumentsFrame(self.content).pack(
                fill="both",
                expand=True
            )

        except Exception as e:
            messagebox.showerror(
                "Documents",
                str(e)
            )

    def categories(self):

        self.clear_content()

        try:
            from categories import CategoriesFrame

            CategoriesFrame(self.content).pack(
                fill="both",
                expand=True
            )

        except Exception as e:
            messagebox.showerror(
                "Categories",
                str(e)
            )

    def settings(self):

        try:
            from settings import SettingsWindow

            SettingsWindow(self.root)

        except Exception as e:
            messagebox.showerror(
                "Settings",
                str(e)
            )

    def logout(self):

        if messagebox.askyesno(
            "Logout",
            "Do you want to logout?"
        ):

            self.root.destroy()

            from login import LoginWindow
            LoginWindow()