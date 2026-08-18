import tkinter as tk
from tkinter import ttk, filedialog, messagebox

from api import api


class MapDocument(tk.Toplevel):

    def __init__(self, parent):

        super().__init__(parent)

        self.title("Map Existing Document")
        self.geometry("500x330")
        self.resizable(False, False)

        # Make window modal and stay on top of parent window
        self.transient(parent)
        self.grab_set()

        self.file_path = ""
        self.category_map = {}

        self.create_ui()
        self.load_categories()

    def create_ui(self):

        tk.Label(self, text="Document Title").place(x=20, y=20)

        self.txt_title = tk.Entry(self, width=42)
        self.txt_title.place(x=140, y=20)

        tk.Label(self, text="Category").place(x=20, y=60)

        self.cmb_category = ttk.Combobox(
            self,
            width=39,
            state="readonly"
        )
        self.cmb_category.place(x=140, y=60)

        tk.Label(self, text="Existing File").place(x=20, y=100)

        self.txt_file = tk.Entry(self, width=32)
        self.txt_file.place(x=140, y=100)

        tk.Button(
            self,
            text="Browse",
            command=self.browse_file
        ).place(x=395, y=96)

        tk.Button(
            self,
            text="Map Document",
            width=15,
            command=self.map_document
        ).place(x=180, y=180)

    def load_categories(self):

        response = api.get("/category/list")

        if not response.get("success"):
            return

        names = []

        for row in response["data"]:

            names.append(row["category_name"])
            self.category_map[row["category_name"]] = row["category_id"]

        self.cmb_category["values"] = names

        if names:
            self.cmb_category.current(0)

    def browse_file(self):

        filename = filedialog.askopenfilename(parent=self)

        # Restore window focus
        self.lift()
        self.focus_force()

        if filename:

            self.file_path = filename

            self.txt_file.delete(0, tk.END)
            self.txt_file.insert(0, filename)

    def map_document(self):

        title = self.txt_title.get().strip()

        if title == "":
            messagebox.showwarning(
                "Document",
                "Enter document title."
            )
            return

        if self.file_path == "":
            messagebox.showwarning(
                "Document",
                "Select a file."
            )
            return

        category = self.cmb_category.get()

        data = {

            "title": title,
            "description": "",
            "category_id": self.category_map[category],
            "file_path": self.file_path,
            "tags": "",
            "created_by": 1
        }

        response = api.post(
            "/document/map-file",
            data
        )

        if response.get("success"):

            messagebox.showinfo(
                "Success",
                "Document mapped successfully."
            )

            self.destroy()

        else:

            messagebox.showerror(
                "Error",
                response.get("message")
            )