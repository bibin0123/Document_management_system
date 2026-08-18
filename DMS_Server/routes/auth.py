# routes/auth.py

from flask import Blueprint, request, jsonify
from database import execute_one

auth_bp = Blueprint("auth", __name__)


@auth_bp.route("/login", methods=["POST"])
def login():

    try:
        data = request.get_json()

        if not data:
            return jsonify({
                "success": False,
                "message": "Invalid request."
            }), 400

        username = data.get("username", "").strip()
        password = data.get("password", "").strip()

        if username == "" or password == "":
            return jsonify({
                "success": False,
                "message": "Username and Password are required."
            }), 400

        sql = """
            SELECT
                user_id,
                username,
                password,
                full_name,
                role,
                status
            FROM users
            WHERE username=%s
        """

        user = execute_one(sql, (username,))

        if user is None:
            return jsonify({
                "success": False,
                "message": "Invalid Username or Password."
            }), 401

        if user["status"] != 1:
            return jsonify({
                "success": False,
                "message": "User account is inactive."
            }), 403

        # Development only (plain-text password)
        # Later we will replace this with password hashing.
        if user["password"] != password:
            return jsonify({
                "success": False,
                "message": "Invalid Username or Password."
            }), 401

        return jsonify({
            "success": True,
            "message": "Login Successful.",
            "user": {
                "user_id": user["user_id"],
                "username": user["username"],
                "full_name": user["full_name"],
                "role": user["role"]
            }
        }), 200

    except Exception as e:
        print(e)

        return jsonify({
            "success": False,
            "message": "Internal Server Error."
        }), 500