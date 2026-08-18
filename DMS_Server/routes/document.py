# routes/document.py (Part 1)

import os
import shutil

import subprocess
from flask import Blueprint, request, jsonify
from werkzeug.utils import secure_filename

from config import UPLOAD_FOLDER, ALLOWED_EXTENSIONS
from database import (
    execute_select,
    execute_insert,
    execute_one,
    execute_update
)

document_bp = Blueprint("document", __name__)


# ==========================================
# Allowed File
# ==========================================

def allowed_file(filename):

    if "." not in filename:
        return False

    extension = filename.rsplit(".", 1)[1].lower()

    return extension in ALLOWED_EXTENSIONS


# ==========================================
# Get Documents
# ==========================================

@document_bp.route("/list", methods=["GET"])
def get_documents():

    try:

        sql = """
        SELECT
            d.document_id,
            d.title,
            d.file_name,
            d.file_type,
            d.file_size,
            d.storage_type,
            d.created_on,
            c.category_name
        FROM documents d
        LEFT JOIN categories c
            ON d.category_id = c.category_id
        WHERE d.status = 1
        ORDER BY d.document_id DESC
        """

        documents = execute_select(sql)

        return jsonify({
            "success": True,
            "data": documents
        })

    except Exception as e:

        return jsonify({
            "success": False,
            "message": str(e)
        }), 500


# ==========================================
# Map Existing File
# ==========================================

@document_bp.route("/map-file", methods=["POST"])
def map_existing_file():

    try:

        data = request.get_json()

        title = data.get("title")
        description = data.get("description")
        category_id = data.get("category_id")
        tags = data.get("tags")
        created_by = data.get("created_by")
        file_path = data.get("file_path")

        if not os.path.exists(file_path):

            return jsonify({
                "success": False,
                "message": "File or folder path does not exist."
            })

        if os.path.isdir(file_path):

            # If user provided a folder path in map-file, automatically route to map_existing_folder
            return map_existing_folder()

        file_name = os.path.basename(file_path)

        extension = os.path.splitext(file_name)[1].replace(".", "").lower()

        file_size = os.path.getsize(file_path)

        sql = """
        INSERT INTO documents
        (
            title,
            description,
            category_id,
            file_name,
            original_file_name,
            file_path,
            storage_type,
            file_type,
            file_extension,
            file_size,
            tags,
            created_by
        )
        VALUES
        (
            %s,%s,%s,%s,%s,%s,
            'MAPPED',
            %s,%s,%s,%s,%s
        )
        """

        document_id = execute_insert(
            sql,
            (
                title,
                description,
                category_id,
                file_name,
                file_name,
                file_path,
                extension.upper(),
                extension,
                file_size,
                tags,
                created_by
            )
        )

        return jsonify({
            "success": True,
            "message": "File mapped successfully.",
            "document_id": document_id
        })

    except Exception as e:

        return jsonify({
            "success": False,
            "message": str(e)
        }), 500


# ==========================================
# Map Existing Folder
# ==========================================

@document_bp.route("/map-folder", methods=["POST"])
def map_existing_folder():

    try:

        data = request.get_json()

        title_prefix = data.get("title", "").strip() if data.get("title") else ""
        category_id = data.get("category_id")
        created_by = data.get("created_by", 1)
        folder_path = data.get("folder_path") or data.get("file_path")
        include_subfolders = data.get("include_subfolders", False)

        if not folder_path or not os.path.exists(folder_path) or not os.path.isdir(folder_path):

            return jsonify({
                "success": False,
                "message": "Folder path does not exist or is not a valid directory."
            })

        mapped_count = 0
        skipped_count = 0

        sql = """
        INSERT INTO documents
        (
            title,
            description,
            category_id,
            file_name,
            original_file_name,
            file_path,
            storage_type,
            file_type,
            file_extension,
            file_size,
            tags,
            created_by
        )
        VALUES
        (
            %s,%s,%s,%s,%s,%s,
            'MAPPED',
            %s,%s,%s,%s,%s
        )
        """

        if include_subfolders:
            file_generator = (
                os.path.join(root, file)
                for root, _, files in os.walk(folder_path)
                for file in files
            )
        else:
            file_generator = (
                os.path.join(folder_path, file)
                for file in os.listdir(folder_path)
                if os.path.isfile(os.path.join(folder_path, file))
            )

        folder_name = os.path.basename(folder_path) or folder_path

        for file_path in file_generator:
            file_name = os.path.basename(file_path)

            # Skip system/hidden files
            if file_name.startswith(".") or file_name.lower() in ["thumbs.db", "desktop.ini"]:
                skipped_count += 1
                continue

            file_base_name = os.path.splitext(file_name)[0]
            if title_prefix:
                doc_title = f"{title_prefix} - {file_base_name}"
            else:
                doc_title = file_base_name

            extension = os.path.splitext(file_name)[1].replace(".", "").lower()
            if not extension:
                extension = "FILE"

            file_size = os.path.getsize(file_path)

            execute_insert(
                sql,
                (
                    doc_title,
                    "",
                    category_id,
                    file_name,
                    file_name,
                    file_path,
                    extension.upper(),
                    extension,
                    file_size,
                    folder_name,
                    created_by
                )
            )
            mapped_count += 1

        return jsonify({
            "success": True,
            "message": f"Successfully mapped {mapped_count} file(s) from folder.",
            "mapped_count": mapped_count,
            "skipped_count": skipped_count
        })

    except Exception as e:

        return jsonify({
            "success": False,
            "message": str(e)
        }), 500


# ==========================================
# Upload File
# ==========================================


@document_bp.route("/upload", methods=["POST"])
def upload_document():

    try:

        if "file" not in request.files:

            return jsonify({
                "success": False,
                "message": "No file selected."
            })

        file = request.files["file"]

        if file.filename == "":

            return jsonify({
                "success": False,
                "message": "No file selected."
            })

        if not allowed_file(file.filename):

            return jsonify({
                "success": False,
                "message": "File type not supported."
            })

        title = request.form.get("title")
        description = request.form.get("description")
        category_id = request.form.get("category_id")
        tags = request.form.get("tags")
        created_by = request.form.get("created_by")

        filename = secure_filename(file.filename)

        save_path = os.path.join(
            UPLOAD_FOLDER,
            filename
        )

        file.save(save_path)

        extension = filename.rsplit(".", 1)[1].lower()

        file_size = os.path.getsize(save_path)

        sql = """
        INSERT INTO documents
        (
            title,
            description,
            category_id,
            file_name,
            original_file_name,
            file_path,
            storage_type,
            file_type,
            file_extension,
            file_size,
            tags,
            created_by
        )
        VALUES
        (
            %s,%s,%s,%s,%s,%s,
            'UPLOADED',
            %s,%s,%s,%s,%s
        )
        """

        document_id = execute_insert(
            sql,
            (
                title,
                description,
                category_id,
                filename,
                filename,
                save_path,
                extension.upper(),
                extension,
                file_size,
                tags,
                created_by
            )
        )

        return jsonify({
            "success": True,
            "message": "Document uploaded successfully.",
            "document_id": document_id
        })

    except Exception as e:

        return jsonify({
            "success": False,
            "message": str(e)
        }), 500

    # ==========================================
    # Search Documents
    # ==========================================

@document_bp.route("/search", methods=["GET"])
def search_documents():

    try:

        keyword = request.args.get("keyword", "").strip()

        sql = """
        SELECT
            d.document_id,
            d.title,
            d.description,
            d.file_name,
            d.file_type,
            d.file_size,
            d.storage_type,
            d.created_on,
            c.category_name
        FROM documents d
        LEFT JOIN categories c
            ON d.category_id = c.category_id
        WHERE
            d.status = 1
            AND
            (
                d.title LIKE %s
                OR d.file_name LIKE %s
                OR REPLACE(d.file_path, '\\\\', '/') LIKE %s
                OR d.tags LIKE %s
                OR d.storage_type LIKE %s
                OR c.category_name LIKE %s
            )
        ORDER BY d.document_id DESC
        """

        normalized_keyword = keyword.replace("\\", "/")
        value = "%" + normalized_keyword + "%"

        result = execute_select(
            sql,
            (
                value,
                value,
                value,
                value,
                value,
                value
            )
        )

        return jsonify({
            "success": True,
            "count": len(result),
            "data": result
        })

    except Exception as e:

        return jsonify({
            "success": False,
            "message": str(e)
        }), 500

    # ==========================================
    # Document Details
    # ==========================================

@document_bp.route("/details/<int:document_id>", methods=["GET"])
def document_details(document_id):

        try:

            sql = """
            SELECT

                d.document_id,
                d.title,
                d.description,
                d.category_id,

                c.category_name,

                d.file_name,
                d.original_file_name,

                d.file_path,

                d.storage_type,

                d.file_type,
                d.file_extension,
                d.file_size,

                d.tags,

                d.created_by,
                d.created_on,

                d.modified_on

            FROM documents d

            LEFT JOIN categories c
            ON d.category_id = c.category_id

            WHERE
                d.document_id=%s
            """

            document = execute_one(
                sql,
                (
                    document_id,
                )
            )

            if document is None:
                return jsonify({

                    "success": False,
                    "message": "Document not found."

                }), 404

            return jsonify({

                "success": True,
                "data": document

            })

        except Exception as e:

            return jsonify({

                "success": False,
                "message": str(e)

            }), 500

# ==========================================
# Update Document
# ==========================================

@document_bp.route("/update", methods=["PUT"])
def update_document():

    try:

        data = request.get_json()

        document_id = data.get("document_id")
        title = data.get("title", "").strip()
        description = data.get("description", "").strip()
        category_id = data.get("category_id")
        tags = data.get("tags", "").strip()

        if not document_id:
            return jsonify({
                "success": False,
                "message": "Document ID is required."
            }), 400

        sql = """
        UPDATE documents
        SET
            title=%s,
            description=%s,
            category_id=%s,
            tags=%s
        WHERE
            document_id=%s
        """

        rows = execute_update(
            sql,
            (
                title,
                description,
                category_id,
                tags,
                document_id
            )
        )

        if rows == 0:
            return jsonify({
                "success": False,
                "message": "Document not found or no changes made."
            }), 404

        return jsonify({
            "success": True,
            "message": "Document updated successfully."
        })

    except Exception as e:

        return jsonify({
            "success": False,
            "message": str(e)
        }), 500


# ==========================================
# Soft Delete Document
# ==========================================

@document_bp.route("/delete/<int:document_id>", methods=["DELETE"])
def delete_document(document_id):

    try:

        sql = """
        UPDATE documents
        SET status=0
        WHERE document_id=%s
        """

        rows = execute_update(
            sql,
            (document_id,)
        )

        if rows == 0:
            return jsonify({
                "success": False,
                "message": "Document not found."
            }), 404

        return jsonify({
            "success": True,
            "message": "Document deleted successfully."
        })

    except Exception as e:

        return jsonify({
            "success": False,
            "message": str(e)
        }), 500


# ==========================================
# Soft Delete Multiple Documents
# ==========================================

@document_bp.route("/delete-multiple", methods=["POST"])
def delete_multiple_documents():

    try:

        data = request.get_json()
        document_ids = data.get("document_ids", [])

        if not document_ids:
            return jsonify({
                "success": False,
                "message": "No document IDs provided."
            }), 400

        format_strings = ','.join(['%s'] * len(document_ids))
        sql = f"UPDATE documents SET status=0 WHERE document_id IN ({format_strings})"

        rows = execute_update(sql, tuple(document_ids))

        return jsonify({
            "success": True,
            "message": f"{rows} document(s) deleted successfully.",
            "deleted_count": rows
        })

    except Exception as e:

        return jsonify({
            "success": False,
            "message": str(e)
        }), 500



# ==========================================
# Restore Document
# ==========================================

@document_bp.route("/restore/<int:document_id>", methods=["PUT"])
def restore_document(document_id):

    try:

        sql = """
        UPDATE documents
        SET status=1
        WHERE document_id=%s
        """

        rows = execute_update(
            sql,
            (document_id,)
        )

        if rows == 0:
            return jsonify({
                "success": False,
                "message": "Document not found."
            }), 404

        return jsonify({
            "success": True,
            "message": "Document restored successfully."
        })

    except Exception as e:

        return jsonify({
            "success": False,
            "message": str(e)
        }), 500


# ==========================================
# Open File
# ==========================================


@document_bp.route("/open/<int:document_id>", methods=["GET"])
def open_file(document_id):

    try:

        sql = """
        SELECT file_path
        FROM documents
        WHERE document_id=%s
        AND status=1
        """

        document = execute_one(sql, (document_id,))

        if document is None:
            return jsonify({
                "success": False,
                "message": "Document not found."
            }), 404

        file_path = document["file_path"]

        if not os.path.exists(file_path):
            return jsonify({
                "success": False,
                "message": "File does not exist."
            }), 404

        os.startfile(file_path)

        return jsonify({
            "success": True,
            "message": "File opened successfully."
        })

    except Exception as e:

        return jsonify({
            "success": False,
            "message": str(e)
        }), 500


# ==========================================
# Open Containing Folder
# ==========================================

@document_bp.route("/open-folder/<int:document_id>", methods=["GET"])
def open_folder(document_id):

    try:

        sql = """
        SELECT file_path
        FROM documents
        WHERE
            document_id=%s
            AND status=1
        """

        document = execute_one(sql, (document_id,))

        if document is None:
            return jsonify({
                "success": False,
                "message": "Document not found."
            }), 404

        file_path = document["file_path"]

        if not os.path.exists(file_path):
            return jsonify({
                "success": False,
                "message": "File does not exist."
            }), 404

        subprocess.Popen(
            [
                "explorer",
                "/select,",
                os.path.normpath(file_path)
            ]
        )

        return jsonify({
            "success": True,
            "message": "Folder opened successfully."
        })

    except Exception as e:

        return jsonify({
            "success": False,
            "message": str(e)
        }), 500


# ==========================================
# File Information
# ==========================================

@document_bp.route("/info/<int:document_id>", methods=["GET"])
def file_information(document_id):

    try:

        sql = """
        SELECT
            title,
            file_name,
            file_path,
            file_type,
            file_extension,
            file_size,
            storage_type,
            created_on
        FROM documents
        WHERE
            document_id=%s
            AND status=1
        """

        document = execute_one(sql, (document_id,))

        if document is None:
            return jsonify({
                "success": False,
                "message": "Document not found."
            }), 404

        if os.path.exists(document["file_path"]):
            document["exists"] = True
            document["last_modified"] = os.path.getmtime(document["file_path"])
        else:
            document["exists"] = False
            document["last_modified"] = None

        return jsonify({
            "success": True,
            "data": document
        })

    except Exception as e:

        return jsonify({
            "success": False,
            "message": str(e)
        }), 500


# ==========================================
# Dashboard Statistics Count
# ==========================================

@document_bp.route("/stats", methods=["GET"])
def get_dashboard_stats():

    try:

        doc_count_res = execute_one("SELECT COUNT(*) AS total FROM documents WHERE status=1")
        cat_count_res = execute_one("SELECT COUNT(*) AS total FROM categories")
        mapped_count_res = execute_one("SELECT COUNT(*) AS total FROM documents WHERE status=1 AND storage_type='MAPPED'")
        uploaded_count_res = execute_one("SELECT COUNT(*) AS total FROM documents WHERE status=1 AND storage_type='UPLOADED'")

        return jsonify({
            "success": True,
            "stats": {
                "documents": doc_count_res["total"] if doc_count_res else 0,
                "categories": cat_count_res["total"] if cat_count_res else 0,
                "mapped_files": mapped_count_res["total"] if mapped_count_res else 0,
                "uploaded_files": uploaded_count_res["total"] if uploaded_count_res else 0
            }
        })

    except Exception as e:

        return jsonify({
            "success": False,
            "message": str(e)
        }), 500