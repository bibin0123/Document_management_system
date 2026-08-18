# ==============================
# Document Management System
# config.py
# ==============================

# ------------------------------
# Application
# ------------------------------

APP_NAME = "Document Management System"
APP_VERSION = "1.0"

# ------------------------------
# API
# ------------------------------

API_BASE_URL = "http://127.0.0.1:5000/api"

# ------------------------------
# Window
# ------------------------------

WINDOW_WIDTH = 1200
WINDOW_HEIGHT = 700

MIN_WIDTH = 1100
MIN_HEIGHT = 650

# ------------------------------
# Theme
# ------------------------------

PRIMARY_COLOR = "#1565C0"
SECONDARY_COLOR = "#1976D2"
SUCCESS_COLOR = "#2E7D32"
WARNING_COLOR = "#EF6C00"
DANGER_COLOR = "#C62828"

BACKGROUND = "#F5F5F5"
CARD_COLOR = "#FFFFFF"

TEXT_COLOR = "#212121"

# ------------------------------
# Fonts
# ------------------------------

FONT = "Segoe UI"

FONT_SMALL = (FONT, 10)
FONT_NORMAL = (FONT, 11)
FONT_BOLD = (FONT, 11, "bold")
FONT_TITLE = (FONT, 16, "bold")

# ------------------------------
# Table
# ------------------------------

ROW_HEIGHT = 28

# ------------------------------
# File Types
# ------------------------------

SUPPORTED_FILES = [

    "pdf",

    "doc",
    "docx",

    "xls",
    "xlsx",

    "ppt",
    "pptx",

    "jpg",
    "jpeg",
    "png",
    "bmp",
    "gif",
    "tiff",

    "mp3",
    "wav",
    "aac",
    "flac",

    "mp4",
    "avi",
    "mov",
    "mkv",

    "zip",
    "rar",
    "7z",

    "txt",
    "csv"
]

# ------------------------------
# Login
# ------------------------------

DEFAULT_USERNAME = ""

# ------------------------------
# Document Storage
# ------------------------------

UPLOAD_FOLDER = "uploads"

# ------------------------------
# Icons
# ------------------------------

ICON_FOLDER = "icons"

PDF_ICON = "pdf.png"
WORD_ICON = "word.png"
EXCEL_ICON = "excel.png"
IMAGE_ICON = "image.png"
VIDEO_ICON = "video.png"
AUDIO_ICON = "audio.png"
ZIP_ICON = "zip.png"
UNKNOWN_ICON = "file.png"