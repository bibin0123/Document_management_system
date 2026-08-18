# Project Memory & Knowledge Base - Document Management System (DMS)

## Overview
Document Management System (DMS) is a multi-tier application consisting of a **Python Tkinter Desktop Client** (`DMS_Client`) and a **Python Flask Backend Server** (`DMS_Server`) backed by a **MySQL Database**.

---

## System Architecture

```
Document Management/
├── startdms.py              # Main application launcher (starts Flask server if needed and launches Tkinter client)
├── startdms.bat / run_dms.bat # Windows batch launchers
├── DMS_Server/              # Flask Backend API
│   ├── app.py               # Flask application & blueprint routes registration
│   ├── config.py            # Flask configuration & defaults
│   ├── database.py          # PyMySQL database connection helper & execution methods
│   ├── db_config.json       # Dynamic MySQL connection configuration
│   └── routes/
│       ├── auth.py          # Authentication endpoints (/api/auth)
│       ├── category.py      # Document category endpoints (/api/category)
│       ├── document.py      # Document upload, search, download, edit endpoints (/api/document)
│       └── database_route.py# Database settings, test connection & SQL backup endpoints (/api/database)
└── DMS_Client/              # Tkinter Desktop Client
    ├── main.py              # Client entry point
    ├── api.py               # API HTTP client singleton (`APIClient`) using `requests`
    ├── config.py            # Client design tokens, colors, window size & defaults
    ├── settings.py          # Settings UI window (App API URL, upload folder, DB connection credentials & DB backup)
    ├── login.py             # Login screen
    ├── dashboard.py         # Main dashboard view
    ├── documents.py         # Document list & management view
    ├── upload_document.py   # File upload screen
    ├── edit_documents.py   # Document metadata editor
    ├── map_document.py      # Document mapping view
    └── categories.py        # Category management view
```

---

## Features & Endpoints

### 1. Database Connection Settings
- Configured via Client Settings UI (`DMS_Client/settings.py`).
- Settings handled: `Host`, `Port`, `Database Name`, `Username`, `Password`.
- Dynamic configuration stored on server side in `DMS_Server/db_config.json`.
- Endpoints:
  - `GET /api/database/config`: Get current database connection details.
  - `POST /api/database/test`: Test connection with given credentials.
  - `POST /api/database/config`: Save and apply new database credentials.

### 2. Database Backup
- Integrated into Client Settings UI (`SettingsWindow` -> "Backup Database...").
- Endpoint:
  - `POST /api/database/backup`: Generates a full `.sql` schema and table data dump using `pymysql` cursor inspection, returning the file download.
- Prompt file save dialog allows the user to select local destination for the `.sql` backup file.

### 3. Authentication & User Management
- Handled in `DMS_Server/routes/auth.py` and `DMS_Client/login.py`.
- Endpoint: `/api/auth/login`.

### 4. Document Management
- Support for uploading, viewing, filtering, editing, downloading, and mapping documents.
- Storage folder: `DMS_Server/uploads/` and client temporary download cache.

---

## Execution Commands

- **Run Application**:
  ```powershell
  python startdms.py
  ```
- **Syntax Verification**:
  ```powershell
  python -m py_compile "DMS_Server\routes\database_route.py" "DMS_Server\database.py" "DMS_Server\app.py" "DMS_Client\api.py" "DMS_Client\settings.py"
  ```
