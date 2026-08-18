import tkinter as tk
from tkinter import ttk, messagebox
from api import api


class CategoriesFrame(tk.Frame):

    def __init__(self, parent):

        super().__init__(parent, bg="white")

        self.create_ui()
        self.load_categories()

    def create_ui(self):

        top = tk.Frame(self, bg="white")
        top.pack(fill="x", padx=10, pady=10)

        tk.Label(
            top,
            text="Categories",
            font=("Segoe UI", 16, "bold"),
            bg="white"
        ).pack(side="left")

        tk.Button(
            top,
            text="Refresh",
            command=self.load_categories
        ).pack(side="right", padx=5)

        self.tree = ttk.Treeview(
            self,
            columns=("ID", "Category"),
            show="headings",
            height=15
        )

        self.tree.heading("ID", text="ID")
        self.tree.heading("Category", text="Category")

        self.tree.column("ID", width=80, anchor="center")
        self.tree.column("Category", width=350)

        self.tree.pack(fill="both", expand=True, padx=10)

        bottom = tk.Frame(self, bg="white")
        bottom.pack(fill="x", padx=10, pady=10)

        tk.Label(
            bottom,
            text="Category"
        ).pack(side="left")

        self.txt_category = tk.Entry(
            bottom,
            width=30
        )

        self.txt_category.pack(
            side="left",
            padx=5
        )

        tk.Button(
            bottom,
            text="Add",
            command=self.add_category
        ).pack(side="left", padx=5)

        tk.Button(
            bottom,
            text="Delete",
            command=self.delete_category
        ).pack(side="left", padx=5)

    def load_categories(self):

        for row in self.tree.get_children():
            self.tree.delete(row)

        response = api.get("/category/list")

        if not response.get("success"):
            messagebox.showerror(
                "Error",
                response.get("message")
            )
            return

        for category in response["data"]:

            self.tree.insert(
                "",
                "end",
                values=(
                    category["category_id"],
                    category["category_name"]
                )
            )

    def add_category(self):

        name = self.txt_category.get().strip()

        if name == "":
            messagebox.showwarning(
                "Category",
                "Enter category name."
            )
            return

        response = api.post(
            "/category/add",
            {
                "category_name": name,
                "description": "",
                "created_by": 1
            }
        )

        messagebox.showinfo(
            "Category",
            response.get("message")
        )

        self.txt_category.delete(0, tk.END)

        self.load_categories()

    def delete_category(self):

        item = self.tree.focus()

        if item == "":
            messagebox.showwarning(
                "Category",
                "Select a category."
            )
            return

        category_id = self.tree.item(item)["values"][0]

        if not messagebox.askyesno(
            "Delete",
            "Delete selected category?"
        ):
            return

        response = api.delete(
            f"/category/delete/{category_id}"
        )

        messagebox.showinfo(
            "Category",
            response.get("message")
        )

        self.load_categories()