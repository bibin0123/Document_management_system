import tkinter as tk
from tkinter import ttk, filedialog, messagebox

from api import api


class MapFolder(tk.Toplevel):

    def __init__(self, parent):

        super().__init__(parent)

        self.title("Map Folder")
        self.geometry("500x300")
        self.resizable(False, False)

        # Make window modal and stay on top of parent window
        self.transient(parent)
        self.grab_set()

        self.folder_path = ""
        self.category_map = {}

        self.create_ui()
        self.load_categories()

    def create_ui(self):

        tk.Label(self, text="Title Name").place(x=20, y=20)

        self.txt_title = tk.Entry(self, width=42)
        self.txt_title.place(x=140, y=20)

        tk.Label(self, text="Category").place(x=20, y=60)

        self.cmb_category = ttk.Combobox(
            self,
            width=39,
            state="readonly"
        )
        self.cmb_category.place(x=140, y=60)

        tk.Label(self, text="Select Folder").place(x=20, y=100)

        self.txt_folder = tk.Entry(self, width=32)
        self.txt_folder.place(x=140, y=100)

        tk.Button(
            self,
            text="Browse",
            command=self.browse_folder
        ).place(x=395, y=96)

        self.var_subfolders = tk.BooleanVar(value=False)
        self.chk_subfolders = tk.Checkbutton(
            self,
            text="Include files in subfolders",
            variable=self.var_subfolders
        )
        self.chk_subfolders.place(x=140, y=140)

        tk.Button(
            self,
            text="Map Folder",
            width=15,
            command=self.map_folder
        ).place(x=180, y=200)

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

    def browse_folder(self):

        folder = filedialog.askdirectory(parent=self)

        # Restore window focus
        self.lift()
        self.focus_force()

        if folder:

            import os
            self.folder_path = folder

            self.txt_folder.delete(0, tk.END)
            self.txt_folder.insert(0, folder)

            # Auto-populate Title Name with the selected folder's name
            folder_name = os.path.basename(folder)
            if not folder_name:
                folder_name = folder
            self.txt_title.delete(0, tk.END)
            self.txt_title.insert(0, folder_name)

    def map_folder(self):

        if self.folder_path == "":
            messagebox.showwarning(
                "Map Folder",
                "Select a folder."
            )
            return

        category = self.cmb_category.get()

        if not category or category not in self.category_map:
            messagebox.showwarning(
                "Map Folder",
                "Select a category."
            )
            return

        title_name = self.txt_title.get().strip()

        data = {
            "title": title_name,
            "category_id": self.category_map[category],
            "folder_path": self.folder_path,
            "include_subfolders": self.var_subfolders.get(),
            "created_by": 1
        }

        response = api.post(
            "/document/map-folder",
            data
        )

        if response.get("success"):

            messagebox.showinfo(
                "Success",
                response.get("message", "Folder mapped successfully.")
            )

            self.destroy()

        else:

            messagebox.showerror(
                "Error",
                response.get("message")
            )

