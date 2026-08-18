import tkinter as tk
from tkinter import ttk, messagebox
from api import api
from upload_document import UploadDocument
from map_document import MapDocument
from map_folder import MapFolder
from edit_documents import EditDocument
from settings import SettingsWindow


class DocumentsFrame(tk.Frame):

    def __init__(self, parent):
        super().__init__(parent, bg="white")

        self.create_ui()
        self.load_documents()

    def create_ui(self):

        # ---------- Top ----------
        top = tk.Frame(self, bg="white")
        top.pack(fill="x", padx=10, pady=10)

        tk.Label(
            top,
            text="Documents",
            bg="white",
            font=("Segoe UI", 16, "bold")
        ).pack(side="left")

        self.txt_search = tk.Entry(top, width=35)
        self.txt_search.pack(side="right", padx=5)

        tk.Button(
            top,
            text="Search",
            command=self.search_documents
        ).pack(side="right", padx=5)

        tk.Button(
            top,
            text="Refresh",
            command=self.load_documents
        ).pack(side="right", padx=5)

        tk.Button(
            top,
            text="Upload",
            command=self.upload_document
        ).pack(side="right", padx=5)

        tk.Button(
            top,
            text="Map File",
            command=self.map_document
        ).pack(side="right", padx=5)

        tk.Button(
            top,
            text="Map Folder",
            command=self.map_folder
        ).pack(side="right", padx=5)

        # ---------- Table ----------
        columns = (
            "ID",
            "Title",
            "Category",
            "Type",
            "Storage",
            "Size"
        )

        self.tree = ttk.Treeview(
            self,
            columns=columns,
            show="headings",
            height=18,
            selectmode="extended"
        )

        for col in columns:
            self.tree.heading(col, text=col)

        self.tree.column("ID", width=60, anchor="center")
        self.tree.column("Title", width=280)
        self.tree.column("Category", width=150)
        self.tree.column("Type", width=80, anchor="center")
        self.tree.column("Storage", width=100, anchor="center")
        self.tree.column("Size", width=100, anchor="e")

        self.tree.pack(fill="both", expand=True, padx=10)

        # ---------- Bottom ----------
        bottom = tk.Frame(self, bg="white")
        bottom.pack(fill="x", padx=10, pady=10)

        tk.Button(
            bottom,
            text="Open",
            command=self.open_document
        ).pack(side="left", padx=5)

        tk.Button(
            bottom,
            text="Open Folder",
            command=self.open_folder
        ).pack(side="left", padx=5)

        tk.Button(
            bottom,
            text="Edit",
            command=self.edit_document
        ).pack(side="left", padx=5)

        tk.Button(
            bottom,
            text="Delete",
            command=self.delete_document
        ).pack(side="left", padx=5)

    # -------------------------
    # Load Documents
    # -------------------------

    def load_documents(self):

        for row in self.tree.get_children():
            self.tree.delete(row)

        response = api.get("/document/list")

        if not response.get("success"):
            messagebox.showerror(
                "Error",
                response.get("message", "Unable to load documents.")
            )
            return

        for doc in response.get("data", []):

            self.tree.insert(
                "",
                "end",
                values=(
                    doc["document_id"],
                    doc["title"],
                    doc["category_name"],
                    doc["file_type"],
                    doc["storage_type"],
                    doc["file_size"]
                )
            )

    # -------------------------
    # Search
    # -------------------------

    def search_documents(self):

        keyword = self.txt_search.get().strip()

        response = api.get(
            "/document/search",
            {"keyword": keyword}
        )

        if not response.get("success"):
            messagebox.showerror("Error", response.get("message"))
            return

        for row in self.tree.get_children():
            self.tree.delete(row)

        for doc in response["data"]:

            self.tree.insert(
                "",
                "end",
                values=(
                    doc["document_id"],
                    doc["title"],
                    doc["category_name"],
                    doc["file_type"],
                    doc["storage_type"],
                    doc["file_size"]
                )
            )

    # -------------------------
    # Selected Document
    # -------------------------

    def selected_document(self):

        items = self.tree.selection()

        if not items:
            messagebox.showwarning(
                "Documents",
                "Select a document."
            )
            return None

        return self.tree.item(items[0])["values"][0]

    def selected_documents(self):

        items = self.tree.selection()

        if not items:
            messagebox.showwarning(
                "Documents",
                "Select at least one document."
            )
            return []

        doc_ids = []
        for item in items:
            values = self.tree.item(item)["values"]
            if values:
                doc_ids.append(values[0])

        return doc_ids

    # -------------------------
    # Actions
    # -------------------------

    def open_document(self):

        doc_id = self.selected_document()

        if doc_id:
            api.get(f"/document/open/{doc_id}")

    def open_folder(self):

        doc_id = self.selected_document()

        if doc_id:
            api.get(f"/document/open-folder/{doc_id}")

    def delete_document(self):

        doc_ids = self.selected_documents()

        if not doc_ids:
            return

        count = len(doc_ids)
        msg = "Are you sure you want to delete this document?" if count == 1 else f"Are you sure you want to delete {count} selected documents?"

        if not messagebox.askyesno("Delete", msg):
            return

        response = api.post(
            "/document/delete-multiple",
            {"document_ids": doc_ids}
        )

        if response and response.get("success"):
            messagebox.showinfo(
                "Documents",
                response.get("message", "Document(s) deleted successfully.")
            )
        else:
            deleted_count = 0
            for doc_id in doc_ids:
                res = api.delete(f"/document/delete/{doc_id}")
                if res and res.get("success"):
                    deleted_count += 1
            messagebox.showinfo(
                "Documents",
                f"{deleted_count} of {count} document(s) deleted successfully."
            )

        self.load_documents()

    # def edit_document(self):
    #     messagebox.showinfo(
    #         "Edit",
    #         "Edit screen will be added next."
    #     )
    def edit_document(self):

        item = self.tree.focus()

        if not item:
            messagebox.showwarning(
                "Document",
                "Select a document."
            )
            return

        values = self.tree.item(item)["values"]

        document = api.get(
            f"/document/details/{values[0]}"
        )

        if not document.get("success"):
            messagebox.showerror(
                "Error",
                document.get("message")
            )
            return



        window = EditDocument(
            self,
            document["data"]
        )

        self.wait_window(window)

        self.load_documents()

    def upload_document(self):
        UploadDocument(self)

        self.load_documents()

    def map_document(self):
        window = MapDocument(self)
        self.wait_window(window)

        self.load_documents()

    def map_folder(self):
        window = MapFolder(self)
        self.wait_window(window)

        self.load_documents()

    def settings(self):



        SettingsWindow(self)