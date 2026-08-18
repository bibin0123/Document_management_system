# config.py

# ==========================
# MySQL Configuration
# ==========================

DB_HOST = "127.0.0.1"
DB_PORT = 3306
DB_USER = "root"
DB_PASSWORD = "1god2with3me"
DB_NAME = "document_management"

# ==========================
# Flask Configuration
# ==========================

HOST = "0.0.0.0"
PORT = 5000
DEBUG = True

# ==========================
# File Upload Configuration
# ==========================

UPLOAD_FOLDER = "uploads"

# Allowed file extensions
ALLOWED_EXTENSIONS = {
    "pdf",
    "doc", "docx",
    "xls", "xlsx",
    "ppt", "pptx",
    "jpg", "jpeg", "png", "gif", "bmp", "tiff",
    "mp3", "wav", "aac", "flac",
    "mp4", "avi", "mov", "mkv", "wmv",
    "txt", "csv", "zip", "rar", "7z"
}

# Maximum upload size (2 GB)
MAX_CONTENT_LENGTH = 2 * 1024 * 1024 * 1024