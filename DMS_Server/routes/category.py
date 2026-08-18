# routes/category.py

from flask import Blueprint, request, jsonify
from database import execute_select, execute_one, execute_insert, execute_update

category_bp = Blueprint("category", __name__)


# ==========================================
# Get All Categories
# ==========================================
@category_bp.route("/list", methods=["GET"])
def get_categories():

    try:

        sql = """
            SELECT
                category_id,
                category_name,
                description,
                status,
                created_on
            FROM categories
            ORDER BY category_name
        """

        categories = execute_select(sql)

        return jsonify({
            "success": True,
            "data": categories
        })

    except Exception as e:
        print(e)

        return jsonify({
            "success": False,
            "message": str(e)
        }), 500


# ==========================================
# Add Category
# ==========================================
@category_bp.route("/add", methods=["POST"])
def add_category():

    try:

        data = request.get_json()

        category_name = data.get("category_name", "").strip()
        description = data.get("description", "").strip()
        created_by = data.get("created_by")

        if category_name == "":
            return jsonify({
                "success": False,
                "message": "Category Name is required."
            }), 400

        check_sql = """
            SELECT category_id
            FROM categories
            WHERE category_name=%s
        """

        exists = execute_one(check_sql, (category_name,))

        if exists:
            return jsonify({
                "success": False,
                "message": "Category already exists."
            })

        sql = """
            INSERT INTO categories
            (
                category_name,
                description,
                created_by
            )
            VALUES
            (
                %s,%s,%s
            )
        """

        category_id = execute_insert(
            sql,
            (
                category_name,
                description,
                created_by
            )
        )

        return jsonify({
            "success": True,
            "message": "Category Added Successfully.",
            "category_id": category_id
        })

    except Exception as e:

        print(e)

        return jsonify({
            "success": False,
            "message": str(e)
        }), 500


# ==========================================
# Update Category
# ==========================================
@category_bp.route("/update", methods=["PUT"])
def update_category():

    try:

        data = request.get_json()

        category_id = data.get("category_id")
        category_name = data.get("category_name")
        description = data.get("description")
        status = data.get("status")

        sql = """
            UPDATE categories
            SET
                category_name=%s,
                description=%s,
                status=%s
            WHERE category_id=%s
        """

        execute_update(
            sql,
            (
                category_name,
                description,
                status,
                category_id
            )
        )

        return jsonify({
            "success": True,
            "message": "Category Updated Successfully."
        })

    except Exception as e:

        print(e)

        return jsonify({
            "success": False,
            "message": str(e)
        }), 500


# ==========================================
# Delete Category
# ==========================================
@category_bp.route("/delete/<int:category_id>", methods=["DELETE"])
def delete_category(category_id):

    try:

        sql = """
            DELETE FROM categories
            WHERE category_id=%s
        """

        execute_update(sql, (category_id,))

        return jsonify({
            "success": True,
            "message": "Category Deleted Successfully."
        })

    except Exception as e:

        print(e)

        return jsonify({
            "success": False,
            "message": str(e)
        }), 500