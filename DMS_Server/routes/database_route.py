# routes/database_route.py

import os
import json
import datetime
from flask import Blueprint, request, jsonify, Response
import pymysql

database_bp = Blueprint("database", __name__)

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_CONFIG_FILE = os.path.join(BASE_DIR, "db_config.json")


def load_db_config():
    """Load database configuration from json file or default config."""
    if os.path.exists(DB_CONFIG_FILE):
        try:
            with open(DB_CONFIG_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception as e:
            print("Error loading db_config.json:", e)

    from config import DB_HOST, DB_PORT, DB_USER, DB_PASSWORD, DB_NAME
    return {
        "host": DB_HOST,
        "port": int(DB_PORT),
        "user": DB_USER,
        "password": DB_PASSWORD,
        "database": DB_NAME
    }


def save_db_config_file(config_data):
    """Save database configuration to json file."""
    with open(DB_CONFIG_FILE, "w", encoding="utf-8") as f:
        json.dump(config_data, f, indent=4)


@database_bp.route("/config", methods=["GET"])
def get_db_config():
    """Return active database configuration."""
    try:
        config = load_db_config()
        return jsonify({
            "success": True,
            "config": config
        }), 200
    except Exception as e:
        return jsonify({
            "success": False,
            "message": str(e)
        }), 500


@database_bp.route("/test", methods=["POST"])
def test_db_config():
    """Test database connection with provided details."""
    try:
        data = request.get_json() or {}
        host = data.get("host", "").strip()
        port = int(data.get("port", 3306))
        user = data.get("user", "").strip()
        password = data.get("password", "")
        database = data.get("database", "").strip()

        if not host or not user or not database:
            return jsonify({
                "success": False,
                "message": "Host, Username, and Database Name are required."
            }), 400

        conn = pymysql.connect(
            host=host,
            port=port,
            user=user,
            password=password,
            database=database,
            charset="utf8mb4",
            connect_timeout=5
        )
        conn.close()

        return jsonify({
            "success": True,
            "message": "Database connection successful!"
        }), 200

    except Exception as e:
        return jsonify({
            "success": False,
            "message": f"Connection failed: {str(e)}"
        }), 400


@database_bp.route("/config", methods=["POST"])
def save_db_config():
    """Test and save database configuration."""
    try:
        data = request.get_json() or {}
        host = data.get("host", "").strip()
        port = int(data.get("port", 3306))
        user = data.get("user", "").strip()
        password = data.get("password", "")
        database = data.get("database", "").strip()

        if not host or not user or not database:
            return jsonify({
                "success": False,
                "message": "Host, Username, and Database Name are required."
            }), 400

        # Test connection before saving
        try:
            conn = pymysql.connect(
                host=host,
                port=port,
                user=user,
                password=password,
                database=database,
                charset="utf8mb4",
                connect_timeout=5
            )
            conn.close()
        except Exception as conn_err:
            return jsonify({
                "success": False,
                "message": f"Cannot save. Connection test failed: {str(conn_err)}"
            }), 400

        config_data = {
            "host": host,
            "port": port,
            "user": user,
            "password": password,
            "database": database
        }

        save_db_config_file(config_data)

        return jsonify({
            "success": True,
            "message": "Database configuration saved successfully."
        }), 200

    except Exception as e:
        return jsonify({
            "success": False,
            "message": str(e)
        }), 500


@database_bp.route("/backup", methods=["POST", "GET"])
def backup_db():
    """Generate database backup SQL file (full or schema only)."""
    try:
        data = request.get_json(silent=True) or {}
        schema_only = request.args.get("schema_only", "").lower() in ["true", "1"] or data.get("schema_only", False)

        cfg = load_db_config()
        host = cfg.get("host")
        port = cfg.get("port", 3306)
        user = cfg.get("user")
        password = cfg.get("password")
        database = cfg.get("database")

        sql_lines = []
        mode_str = "Schema Only Backup" if schema_only else "Full Database Backup"
        sql_lines.append(f"-- Document Management System Database Backup ({mode_str})")
        sql_lines.append(f"-- Timestamp: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        sql_lines.append(f"-- Database: {database}")
        sql_lines.append(f"\nSET FOREIGN_KEY_CHECKS=0;\n")

        conn = pymysql.connect(
            host=host,
            port=port,
            user=user,
            password=password,
            database=database,
            charset="utf8mb4",
            cursorclass=pymysql.cursors.DictCursor
        )

        with conn.cursor() as cursor:
            # Fetch all tables
            cursor.execute("SHOW TABLES")
            tables_result = cursor.fetchall()
            table_key = f"Tables_in_{database}"

            tables = []
            for row in tables_result:
                if table_key in row:
                    tables.append(row[table_key])
                else:
                    tables.append(list(row.values())[0])

            for table in tables:
                sql_lines.append(f"\n-- --------------------------------------------------")
                sql_lines.append(f"-- Table structure for table `{table}`")
                sql_lines.append(f"-- --------------------------------------------------")
                sql_lines.append(f"DROP TABLE IF EXISTS `{table}`;")

                # Get create table
                cursor.execute(f"SHOW CREATE TABLE `{table}`")
                create_row = cursor.fetchone()
                create_sql = create_row.get("Create Table") if "Create Table" in create_row else list(create_row.values())[1]
                sql_lines.append(f"{create_sql};\n")

                # Get table data if not schema_only
                if not schema_only:
                    sql_lines.append(f"-- Data for table `{table}`")
                    cursor.execute(f"SELECT * FROM `{table}`")
                    rows = cursor.fetchall()

                    if rows:
                        for r in rows:
                            cols = list(r.keys())
                            col_names = ", ".join([f"`{c}`" for c in cols])

                            val_list = []
                            for c in cols:
                                val = r[c]
                                if val is None:
                                    val_list.append("NULL")
                                elif isinstance(val, (int, float)):
                                    val_list.append(str(val))
                                elif isinstance(val, (bytes, bytearray)):
                                    hex_val = val.hex()
                                    val_list.append(f"X'{hex_val}'")
                                elif isinstance(val, (datetime.datetime, datetime.date)):
                                    val_list.append(f"'{val}'")
                                else:
                                    escaped = str(val).replace("\\", "\\\\").replace("'", "\\'").replace("\n", "\\n").replace("\r", "\\r")
                                    val_list.append(f"'{escaped}'")

                            vals_str = ", ".join(val_list)
                            sql_lines.append(f"INSERT INTO `{table}` ({col_names}) VALUES ({vals_str});")

        conn.close()
        sql_lines.append(f"\nSET FOREIGN_KEY_CHECKS=1;\n")
        sql_content = "\n".join(sql_lines)

        suffix = "schema" if schema_only else "backup"
        filename = f"{database}_{suffix}_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.sql"

        return Response(
            sql_content,
            mimetype="text/plain",
            headers={"Content-disposition": f"attachment; filename={filename}"}
        )

    except Exception as e:
        return jsonify({
            "success": False,
            "message": f"Backup failed: {str(e)}"
        }), 500


@database_bp.route("/import", methods=["POST"])
def import_db():
    """Import and execute SQL dump file into the database."""
    try:
        sql_content = ""

        if "file" in request.files:
            file = request.files["file"]
            if file and file.filename != "":
                sql_content = file.read().decode("utf-8", errors="replace")
        elif request.data:
            sql_content = request.data.decode("utf-8", errors="replace")
        else:
            json_data = request.get_json(silent=True) or {}
            sql_content = json_data.get("sql", "")

        if not sql_content.strip():
            return jsonify({
                "success": False,
                "message": "No SQL content or file provided for import."
            }), 400

        cfg = load_db_config()
        host = cfg.get("host")
        port = cfg.get("port", 3306)
        user = cfg.get("user")
        password = cfg.get("password")
        database = cfg.get("database")

        conn = pymysql.connect(
            host=host,
            port=port,
            user=user,
            password=password,
            database=database,
            charset="utf8mb4",
            autocommit=True
        )

        with conn.cursor() as cursor:
            # Disable FK checks temporarily for restore
            cursor.execute("SET FOREIGN_KEY_CHECKS=0;")

            # Split statements by semicolon while ignoring statements inside quotes if simple, or execute statement batches
            statements = [stmt.strip() for stmt in sql_content.split(";") if stmt.strip()]
            executed_count = 0
            for stmt in statements:
                # Skip comments or empty lines
                lines = [l for l in stmt.splitlines() if not l.strip().startswith("--") and not l.strip().startswith("/*")]
                clean_stmt = "\n".join(lines).strip()
                if clean_stmt:
                    cursor.execute(clean_stmt)
                    executed_count += 1

            cursor.execute("SET FOREIGN_KEY_CHECKS=1;")

        conn.close()

        return jsonify({
            "success": True,
            "message": f"Database import successful! Executed {executed_count} statements."
        }), 200

    except Exception as e:
        return jsonify({
            "success": False,
            "message": f"Import failed: {str(e)}"
        }), 500

