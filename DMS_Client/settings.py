import os
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

import config
from api import api


class SettingsWindow(tk.Toplevel):

    def __init__(self, parent):

        super().__init__(parent)

        self.title("Settings")
        self.geometry("620x570")
        self.resizable(False, False)

        # Make window modal
        self.transient(parent)
        self.grab_set()

        self.show_password_var = tk.BooleanVar(value=False)

        self.create_ui()
        self.load_db_settings()

    def create_ui(self):
        # Container padding
        main_frame = tk.Frame(self, padx=15, pady=15)
        main_frame.pack(fill=tk.BOTH, expand=True)

        # -------------------------------------------------------------
        # 1. General Settings
        # -------------------------------------------------------------
        group_general = tk.LabelFrame(main_frame, text=" App Configuration ", font=(config.FONT, 10, "bold"), padx=10, pady=10)
        group_general.pack(fill=tk.X, pady=(0, 10))

        tk.Label(group_general, text="API URL:").grid(row=0, column=0, sticky="w", pady=5)
        self.txt_api = tk.Entry(group_general, width=45)
        self.txt_api.grid(row=0, column=1, columnspan=2, sticky="w", padx=5, pady=5)
        self.txt_api.insert(0, config.API_BASE_URL)

        tk.Label(group_general, text="Upload Folder:").grid(row=1, column=0, sticky="w", pady=5)
        self.txt_folder = tk.Entry(group_general, width=34)
        self.txt_folder.grid(row=1, column=1, sticky="w", padx=5, pady=5)
        self.txt_folder.insert(0, config.UPLOAD_FOLDER)

        btn_browse = tk.Button(group_general, text="Browse...", command=self.select_folder)
        btn_browse.grid(row=1, column=2, sticky="w", padx=2, pady=5)

        # -------------------------------------------------------------
        # 2. Database Connection Settings
        # -------------------------------------------------------------
        group_db = tk.LabelFrame(main_frame, text=" Database Connection ", font=(config.FONT, 10, "bold"), padx=10, pady=10)
        group_db.pack(fill=tk.X, pady=(0, 10))

        tk.Label(group_db, text="Host:").grid(row=0, column=0, sticky="w", pady=4)
        self.txt_db_host = tk.Entry(group_db, width=22)
        self.txt_db_host.grid(row=0, column=1, sticky="w", padx=5, pady=4)

        tk.Label(group_db, text="Port:").grid(row=0, column=2, sticky="w", pady=4, padx=(15, 0))
        self.txt_db_port = tk.Entry(group_db, width=10)
        self.txt_db_port.grid(row=0, column=3, sticky="w", padx=5, pady=4)
        self.txt_db_port.insert(0, "3306")

        tk.Label(group_db, text="Database Name:").grid(row=1, column=0, sticky="w", pady=4)
        self.txt_db_name = tk.Entry(group_db, width=22)
        self.txt_db_name.grid(row=1, column=1, sticky="w", padx=5, pady=4)

        tk.Label(group_db, text="Username:").grid(row=2, column=0, sticky="w", pady=4)
        self.txt_db_user = tk.Entry(group_db, width=22)
        self.txt_db_user.grid(row=2, column=1, sticky="w", padx=5, pady=4)

        tk.Label(group_db, text="Password:").grid(row=3, column=0, sticky="w", pady=4)
        self.txt_db_pass = tk.Entry(group_db, width=22, show="*")
        self.txt_db_pass.grid(row=3, column=1, sticky="w", padx=5, pady=4)

        chk_show_pass = tk.Checkbutton(
            group_db,
            text="Show",
            variable=self.show_password_var,
            command=self.toggle_password_visibility
        )
        chk_show_pass.grid(row=3, column=2, sticky="w", padx=5, pady=4)

        db_btn_frame = tk.Frame(group_db)
        db_btn_frame.grid(row=4, column=0, columnspan=4, sticky="w", pady=(10, 2))

        btn_test_db = tk.Button(db_btn_frame, text="Test Connection", bg="#E0E0E0", width=14, command=self.test_db_connection)
        btn_test_db.pack(side=tk.LEFT, padx=(0, 10))

        btn_save_db = tk.Button(db_btn_frame, text="Save DB Settings", bg="#1976D2", fg="white", width=14, command=self.save_db_settings)
        btn_save_db.pack(side=tk.LEFT)

        # -------------------------------------------------------------
        # 3. Database Backup & Restore
        # -------------------------------------------------------------
        group_backup = tk.LabelFrame(main_frame, text=" Database Backup & Restore ", font=(config.FONT, 10, "bold"), padx=10, pady=10)
        group_backup.pack(fill=tk.X, pady=(0, 15))

        lbl_info = tk.Label(
            group_backup,
            text="Backup full database, export table structure schema, or restore from SQL backup file.",
            fg="#555555"
        )
        lbl_info.pack(anchor="w", padx=5, pady=(0, 8))

        btn_row = tk.Frame(group_backup)
        btn_row.pack(fill=tk.X, padx=5)

        btn_backup = tk.Button(
            btn_row,
            text="Backup Full DB",
            bg="#2E7D32",
            fg="white",
            font=(config.FONT, 9, "bold"),
            command=self.backup_database
        )
        btn_backup.pack(side=tk.LEFT, padx=(0, 5))

        btn_schema = tk.Button(
            btn_row,
            text="Export Structure Only",
            bg="#00796B",
            fg="white",
            font=(config.FONT, 9, "bold"),
            command=self.export_schema_only
        )
        btn_schema.pack(side=tk.LEFT, padx=5)

        btn_import = tk.Button(
            btn_row,
            text="Import Database...",
            bg="#D84315",
            fg="white",
            font=(config.FONT, 9, "bold"),
            command=self.import_database
        )
        btn_import.pack(side=tk.RIGHT)

        # -------------------------------------------------------------
        # Bottom Control Buttons
        # -------------------------------------------------------------
        bottom_frame = tk.Frame(main_frame)
        bottom_frame.pack(fill=tk.X, side=tk.BOTTOM)

        btn_about = tk.Button(bottom_frame, text="About", width=10, command=self.about)
        btn_about.pack(side=tk.LEFT)

        btn_close = tk.Button(bottom_frame, text="Close", width=10, command=self.destroy)
        btn_close.pack(side=tk.RIGHT, padx=(5, 0))

        btn_save_all = tk.Button(bottom_frame, text="Save Settings", width=14, bg="#1565C0", fg="white", command=self.save_general_settings)
        btn_save_all.pack(side=tk.RIGHT)

    def toggle_password_visibility(self):
        if self.show_password_var.get():
            self.txt_db_pass.config(show="")
        else:
            self.txt_db_pass.config(show="*")

    def select_folder(self):
        folder = filedialog.askdirectory()
        if folder:
            self.txt_folder.delete(0, tk.END)
            self.txt_folder.insert(0, folder)

    def load_db_settings(self):
        res = api.get_db_config()
        if res and res.get("success"):
            cfg = res.get("config", {})
            self.txt_db_host.delete(0, tk.END)
            self.txt_db_host.insert(0, cfg.get("host", "127.0.0.1"))

            self.txt_db_port.delete(0, tk.END)
            self.txt_db_port.insert(0, str(cfg.get("port", 3306)))

            self.txt_db_name.delete(0, tk.END)
            self.txt_db_name.insert(0, cfg.get("database", "document_management"))

            self.txt_db_user.delete(0, tk.END)
            self.txt_db_user.insert(0, cfg.get("user", "root"))

            self.txt_db_pass.delete(0, tk.END)
            self.txt_db_pass.insert(0, cfg.get("password", ""))

    def get_db_form_data(self):
        return {
            "host": self.txt_db_host.get().strip(),
            "port": self.txt_db_port.get().strip(),
            "database": self.txt_db_name.get().strip(),
            "user": self.txt_db_user.get().strip(),
            "password": self.txt_db_pass.get()
        }

    def test_db_connection(self):
        data = self.get_db_form_data()
        res = api.test_db_config(data)
        if res and res.get("success"):
            messagebox.showinfo("Database Connection", res.get("message", "Database connection successful!"))
        else:
            msg = res.get("message", "Failed to connect to database.") if res else "No response from server."
            messagebox.showerror("Database Connection Error", msg)

    def save_db_settings(self):
        data = self.get_db_form_data()
        res = api.save_db_config(data)
        if res and res.get("success"):
            messagebox.showinfo("Database Settings", res.get("message", "Database configuration saved."))
        else:
            msg = res.get("message", "Failed to save database configuration.") if res else "No response from server."
            messagebox.showerror("Error", msg)

    def save_general_settings(self):
        config.API_BASE_URL = self.txt_api.get().strip()
        config.UPLOAD_FOLDER = self.txt_folder.get().strip()
        api.base_url = config.API_BASE_URL

        # Also attempt saving database settings if user modified them
        self.save_db_settings()

    def backup_database(self, schema_only=False):
        res = api.backup_database(schema_only=schema_only)
        if not res or not res.get("success"):
            msg = res.get("message", "Backup failed.") if res else "No response from server."
            messagebox.showerror("Backup Error", msg)
            return

        default_filename = res.get("filename", "database_schema.sql" if schema_only else "database_backup.sql")
        content = res.get("content")

        dialog_title = "Save Database Structure Schema" if schema_only else "Save Full Database Backup"
        file_path = filedialog.asksaveasfilename(
            title=dialog_title,
            defaultextension=".sql",
            initialfile=default_filename,
            filetypes=[("SQL Files", "*.sql"), ("All Files", "*.*")]
        )

        if file_path:
            try:
                with open(file_path, "wb") as f:
                    f.write(content)
                messagebox.showinfo("Export Success", f"File saved successfully to:\n{file_path}")
            except Exception as e:
                messagebox.showerror("File Error", f"Failed to write file:\n{str(e)}")

    def export_schema_only(self):
        self.backup_database(schema_only=True)

    def import_database(self):
        confirm = messagebox.askyesno(
            "Confirm Database Import",
            "WARNING: Importing a SQL backup file will execute SQL statements on your current database. "
            "Existing table structures or data may be modified or replaced.\n\n"
            "Are you sure you want to proceed?"
        )
        if not confirm:
            return

        file_path = filedialog.askopenfilename(
            title="Select SQL Backup File to Import",
            filetypes=[("SQL Files", "*.sql"), ("All Files", "*.*")]
        )

        if not file_path:
            return

        res = api.import_database(file_path)
        if res and res.get("success"):
            messagebox.showinfo("Import Successful", res.get("message", "Database imported successfully!"))
        else:
            msg = res.get("message", "Import failed.") if res else "No response from server."
            messagebox.showerror("Import Error", msg)

    def about(self):
        messagebox.showinfo(
            "About",
            "Document Management System\n\n"
            "Version : 1.0\n"
            "Frontend : Python Tkinter\n"
            "Backend : Flask\n"
            "Database : MySQL\n"
            "Developer : Bibin Varghese"
        )