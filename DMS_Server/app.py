# app.py

import os

from flask import Flask, jsonify
from flask_cors import CORS

from config import HOST, PORT, DEBUG, UPLOAD_FOLDER

# Route Files
from routes.auth import auth_bp
from routes.category import category_bp
from routes.document import document_bp
from routes.database_route import database_bp

app = Flask(__name__)

# Enable CORS
CORS(app)

# Upload Folder
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER

# Create upload folder automatically
if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)


@app.route("/")
def home():

    return jsonify({
        "application": "Document Management System API",
        "version": "1.0",
        "status": "Running"
    })


# Register Routes
app.register_blueprint(auth_bp, url_prefix="/api/auth")
app.register_blueprint(category_bp, url_prefix="/api/category")
app.register_blueprint(document_bp, url_prefix="/api/document")
app.register_blueprint(database_bp, url_prefix="/api/database")


if __name__ == "__main__":

    app.run(
        host=HOST,
        port=PORT,
        debug=DEBUG
    )