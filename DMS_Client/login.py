# login.py

import tkinter as tk
from tkinter import ttk, messagebox

from api import api
from config import (
    APP_NAME,
    WINDOW_WIDTH,
    WINDOW_HEIGHT,
    PRIMARY_COLOR,
    BACKGROUND,
    FONT_NORMAL,
    FONT_BOLD,
    FONT_TITLE
)


class LoginWindow:

    def __init__(self):

        self.root = tk.Tk()

        self.root.title(APP_NAME + " - Login")
        self.root.geometry(f"{WINDOW_WIDTH}x{WINDOW_HEIGHT}")
        self.root.configure(bg=BACKGROUND)
        self.root.resizable(False, False)

        self.user_data = None

        self.create_ui()

        self.root.mainloop()

    # ---------------------------------
    # UI
    # ---------------------------------

    def create_ui(self):

        frame = tk.Frame(
            self.root,
            bg="white",
            bd=1,
            relief="solid"
        )

        frame.place(
            relx=0.5,
            rely=0.5,
            anchor="center",
            width=420,
            height=320
        )

        tk.Label(
            frame,
            text="Document Management System",
            font=FONT_TITLE,
            bg="white",
            fg=PRIMARY_COLOR
        ).pack(pady=(25, 5))

        tk.Label(
            frame,
            text="Login",
            font=FONT_BOLD,
            bg="white"
        ).pack(pady=(0, 20))

        tk.Label(
            frame,
            text="Username",
            bg="white",
            font=FONT_NORMAL
        ).pack(anchor="w", padx=30)

        self.txt_username = ttk.Entry(
            frame,
            width=35
        )

        self.txt_username.pack(
            padx=30,
            pady=5
        )

        tk.Label(
            frame,
            text="Password",
            bg="white",
            font=FONT_NORMAL
        ).pack(anchor="w", padx=30)

        self.txt_password = ttk.Entry(
            frame,
            show="*",
            width=35
        )

        self.txt_password.pack(
            padx=30,
            pady=5
        )

        ttk.Button(
            frame,
            text="Login",
            command=self.login
        ).pack(
            pady=25,
            ipadx=20,
            ipady=5
        )

        self.txt_username.focus()

        self.root.bind(
            "<Return>",
            lambda e: self.login()
        )

    # ---------------------------------
    # Login
    # ---------------------------------

    def login(self):

        username = self.txt_username.get().strip()
        password = self.txt_password.get().strip()

        if username == "":
            messagebox.showwarning(
                APP_NAME,
                "Enter Username."
            )
            return

        if password == "":
            messagebox.showwarning(
                APP_NAME,
                "Enter Password."
            )
            return

        response = api.post(
            "/auth/login",
            {
                "username": username,
                "password": password
            }
        )

        if not response.get("success"):

            messagebox.showerror(
                APP_NAME,
                response.get(
                    "message",
                    "Login Failed."
                )
            )

            return

        self.user_data = response["user"]

        messagebox.showinfo(
            APP_NAME,
            "Login Successful."
        )

        self.root.destroy()

        from dashboard import Dashboard

        Dashboard(self.user_data)


if __name__ == "__main__":

    LoginWindow()