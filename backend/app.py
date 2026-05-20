# backend/app.py — Flask API (ไม่โหลดโมเดล AI)
import os
import firebase_admin
from firebase_admin import credentials
from flask import Flask, redirect, url_for, session
from flask_cors import CORS

from config import config
from extenstions import mail
from utils.db import get_db
from routes.upload import upload_bp
from routes.auth import auth_bp
from routes.hod import hod_bp
from routes.lecturer import lecturer_bp
from routes.company import company_bp


def create_app(config_name=None):
    config_name = config_name or os.getenv("FLASK_ENV", "development")
    app = Flask(__name__, template_folder="templates")
    app.config.from_object(config[config_name])

    mail.init_app(app)

    frontend_url = app.config.get("FRONTEND_URL", "http://localhost:3000")
    CORS(
        app,
        origins=[frontend_url, "http://localhost:3000"],
        supports_credentials=True,
        allow_headers=["Content-Type"],
    )

    upload_dir = app.config["UPLOAD_FOLDER"]
    if not os.path.exists(upload_dir):
        os.makedirs(upload_dir)

    if not firebase_admin._apps:
        cred_path = app.config.get("FIREBASE_CREDENTIALS", "serviceAccountKey.json")
        if os.path.exists(cred_path):
            try:
                cred = credentials.Certificate(cred_path)
                firebase_admin.initialize_app(cred)
                print("Firebase initialized.")
            except Exception as e:
                print(f"Firebase failed: {e}")

    with app.app_context():
        get_db()
        app.register_blueprint(upload_bp)
        app.register_blueprint(auth_bp)
        app.register_blueprint(hod_bp)
        app.register_blueprint(lecturer_bp)
        app.register_blueprint(company_bp)

    @app.route("/")
    def index():
        if "user_id" not in session:
            return redirect(f"{frontend_url}/login")
        role = session.get("role")
        if role == "hod":
            return redirect(url_for("hod.dashboard"))
        if role == "lecturer":
            return redirect(url_for("lecturer.dashboard"))
        return redirect(url_for("upload.upload_page"))

    @app.route("/health")
    def health():
        return {"status": "ok", "service": "internship-backend"}

    @app.errorhandler(404)
    def not_found(error):
        return "<h1>404 - ไม่พบหน้านี้</h1>", 404

    return app


if __name__ == "__main__":
    app = create_app()
    port = int(os.getenv("PORT", "5000"))
    app.run(host="0.0.0.0", port=port, debug=app.config.get("DEBUG", False))
