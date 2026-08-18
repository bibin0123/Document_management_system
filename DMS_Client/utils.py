import os
from datetime import datetime


def format_file_size(size):
    """
    Convert bytes to readable format.
    """

    if size < 1024:
        return f"{size} Bytes"

    elif size < 1024 * 1024:
        return f"{size / 1024:.2f} KB"

    elif size < 1024 * 1024 * 1024:
        return f"{size / (1024 * 1024):.2f} MB"

    else:
        return f"{size / (1024 * 1024 * 1024):.2f} GB"


def get_file_extension(file_path):
    """
    Returns file extension.
    """

    return os.path.splitext(file_path)[1].lower()


def get_file_name(file_path):
    """
    Returns only file name.
    """

    return os.path.basename(file_path)


def file_exists(file_path):
    """
    Check whether file exists.
    """

    return os.path.isfile(file_path)


def folder_exists(folder_path):
    """
    Check whether folder exists.
    """

    return os.path.isdir(folder_path)


def current_datetime():
    """
    Current date and time.
    """

    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def format_date(date_string):
    """
    Convert YYYY-MM-DD HH:MM:SS to DD-MM-YYYY HH:MM AM/PM.
    """

    try:
        dt = datetime.strptime(date_string, "%Y-%m-%d %H:%M:%S")
        return dt.strftime("%d-%m-%Y %I:%M %p")
    except:
        return date_string


def get_file_size(file_path):
    """
    Returns file size in bytes.
    """

    if os.path.exists(file_path):
        return os.path.getsize(file_path)

    return 0


def is_supported_file(file_path):
    """
    Check supported document types.
    """

    supported = [
        ".pdf",
        ".doc",
        ".docx",
        ".xls",
        ".xlsx",
        ".ppt",
        ".pptx",
        ".txt",
        ".jpg",
        ".jpeg",
        ".png",
        ".gif",
        ".bmp",
        ".mp3",
        ".wav",
        ".mp4",
        ".avi",
        ".mkv",
        ".zip",
        ".rar"
    ]

    return get_file_extension(file_path) in supported


def clear_entry(entry):
    """
    Clear a Tkinter Entry widget.
    """

    entry.delete(0, "end")


def center_window(window, width, height):
    """
    Center a Tkinter window on screen.
    """

    screen_width = window.winfo_screenwidth()
    screen_height = window.winfo_screenheight()

    x = int((screen_width - width) / 2)
    y = int((screen_height - height) / 2)

    window.geometry(f"{width}x{height}+{x}+{y}")