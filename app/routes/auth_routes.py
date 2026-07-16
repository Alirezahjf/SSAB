"""Auth Routes (نسخه وب)"""
from flask import Blueprint, render_template, redirect, url_for, request, session
from app.services.auth_service import AuthService

auth_bp = Blueprint("auth", __name__)
auth_service = AuthService()

@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        if auth_service.authenticate(request.form.get("username", ""), request.form.get("password", "")):
            session["admin"] = True
            return redirect(url_for("dashboard.dashboard"))
        return render_template("auth/login.html", error="ورود ناموفق")
    return render_template("auth/login.html")
