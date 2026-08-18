import tkinter as tk
from tkinter import ttk, filedialog, messagebox

from api import api


class UploadDocument(tk.Toplevel):

    def __init__(self, parent):

        super().__init__(parent)

        self.title("Upload Document")
        self.geometry("500x320")
        self.resizable(False, False)

        # Make window modal and stay on top of parent window
        self.transient(parent)
        self.grab_set()

        self.file_path = ""

        self.create_ui()
        self.load_categories()

    def create_ui(self):

        tk.Label(self, text="Title").place(x=20, y=20)

        self.txt_title = tk.Entry(self, width=45)
        self.txt_title.place(x=120, y=20)

        tk.Label(self, text="Category").place(x=20, y=60)

        self.cmb_category = ttk.Combobox(
            self,
            state="readonly",
            width=42
        )
        self.cmb_category.place(x=120, y=60)

        tk.Label(self, text="File").place(x=20, y=100)

        self.txt_file = tk.Entry(self, width=35)
        self.txt_file.place(x=120, y=100)

        tk.Button(
            self,
            text="Browse",
            command=self.browse_file
        ).place(x=400, y=96)

        tk.Button(
            self,
            text="Upload",
            width=15,
            command=self.upload
        ).place(x=180, y=180)

    def load_categories(self):

        response = api.get("/category/list")

        self.category_map = {}

        if response.get("success"):

            names = []

            for item in response["data"]:
                names.append(item["category_name"])
                self.category_map[item["category_name"]] = item["category_id"]

            self.cmb_category["values"] = names

            if names:
                self.cmb_category.current(0)

    def browse_file(self):

        file = filedialog.askopenfilename(parent=self)

        # Restore window focus
        self.lift()
        self.focus_force()

        if file:

            self.file_path = file

            self.txt_file.delete(0, tk.END)
            self.txt_file.insert(0, file)

    def upload(self):

        title = self.txt_title.get().strip()

        if title == "":
            messagebox.showwarning(
                "Upload",
                "Enter document title."
            )
            return

        if self.file_path == "":
            messagebox.showwarning(
                "Upload",
                "Select a file."
            )
            return

        category = self.cmb_category.get()

        data = {

            "title": title,
            "description": "",
            "category_id": self.category_map[category],
            "tags": "",
            "created_by": 1
        }

        response = api.upload(
            "/document/upload",
            data,
            self.file_path
        )

        if response.get("success"):

            messagebox.showinfo(
                "Upload",
                "Document uploaded successfully."
            )

            self.destroy()

        else:

            messagebox.showerror(
                "Upload",
                response.get("message")
            )


