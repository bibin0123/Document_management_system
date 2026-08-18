import tkinter as tk
from tkinter import ttk, messagebox

from api import api


class EditDocument(tk.Toplevel):

    def __init__(self, parent, document):

        super().__init__(parent)

        self.title("Edit Document")
        self.geometry("520x400")
        self.resizable(False, False)

        self.document = document
        self.category_map = {}

        self.create_ui()
        self.load_categories()
        self.load_data()

    def create_ui(self):

        tk.Label(self, text="Title").place(x=20, y=20)

        self.txt_title = tk.Entry(self, width=45)
        self.txt_title.place(x=120, y=20)

        tk.Label(self, text="Category").place(x=20, y=60)

        self.cmb_category = ttk.Combobox(
            self,
            width=42,
            state="readonly"
        )
        self.cmb_category.place(x=120, y=60)

        tk.Label(self, text="Description").place(x=20, y=100)

        self.txt_description = tk.Text(
            self,
            width=42,
            height=6
        )
        self.txt_description.place(x=120, y=100)

        tk.Label(self, text="Tags").place(x=20, y=230)

        self.txt_tags = tk.Entry(
            self,
            width=45
        )
        self.txt_tags.place(x=120, y=230)

        tk.Button(
            self,
            text="Update",
            width=15,
            command=self.update_document
        ).place(x=190, y=300)

    def load_categories(self):

        response = api.get("/category/list")

        if not response.get("success"):
            return

        names = []

        for row in response["data"]:

            names.append(row["category_name"])
            self.category_map[row["category_name"]] = row["category_id"]

        self.cmb_category["values"] = names

    def load_data(self):

        self.txt_title.insert(
            0,
            self.document["title"]
        )

        self.txt_description.insert(
            "1.0",
            self.document.get("description", "")
        )

        self.txt_tags.insert(
            0,
            self.document.get("tags", "")
        )

        category_name = self.document.get("category_name", "")

        if category_name in self.category_map:
            self.cmb_category.set(category_name)

    def update_document(self):

        title = self.txt_title.get().strip()

        if title == "":
            messagebox.showwarning(
                "Document",
                "Enter document title."
            )
            return

        category = self.cmb_category.get()

        data = {

            "document_id": self.document["document_id"],
            "title": title,
            "description": self.txt_description.get(
                "1.0",
                "end"
            ).strip(),
            "category_id": self.category_map[category],
            "tags": self.txt_tags.get().strip()

        }

        response = api.put(
            "/document/update",
            data
        )

        if response.get("success"):

            messagebox.showinfo(
                "Success",
                "Document updated successfully."
            )

            self.destroy()

        else:

            messagebox.showerror(
                "Error",
                response.get("message")
            )