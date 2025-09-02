import os
from flask import Flask, render_template, request, redirect, url_for, session, flash
from dotenv import load_dotenv
from services import api_client as api

load_dotenv()

def create_app():
    app = Flask(__name__, static_folder="static", template_folder="templates")
    app.secret_key = os.getenv("SECRET_KEY", "dev-only")  # session key

    @app.get("/")
    def home():
        return redirect(url_for("dashboard"))

    @app.get("/dashboard")
    def dashboard():
        if not session.get("username"):
            return redirect(url_for("login_form"))
        customers = []
        try:
            customers = api.list_customers()
        except Exception as e:
            flash(f"Error loading customers: {e}", "danger")
        return render_template("dashboard.html", customers=customers)

    # ---------- Auth ----------
    @app.get("/login")
    def login_form():
        return render_template("login.html")

    @app.post("/login")
    def login_submit():
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        try:
            data = api.login(username, password)
            session["username"] = data.get("username")
            flash("Login successful", "success")
            return redirect(url_for("dashboard"))
        except api.ApiError as e:
            flash(str(e), "danger")
            return redirect(url_for("login_form"))

    @app.get("/logout")
    def logout():
        session.clear()
        flash("Logged out", "info")
        return redirect(url_for("login_form"))

    @app.get("/register")
    def register_form():
        return render_template("register.html")

    @app.post("/register")
    def register_submit():
        username = request.form.get("username", "").strip()
        email = request.form.get("email", "").strip()
        password = request.form.get("password", "")
        confirm = request.form.get("confirm_password", "")
        if password != confirm:
            flash("Passwords do not match", "danger")
            return redirect(url_for("register_form"))
        try:
            api.register(username, email, password)
            flash("Account created. Please login.", "success")
            return redirect(url_for("login_form"))
        except api.ApiError as e:
            flash(str(e), "danger")
            return redirect(url_for("register_form"))

    @app.get("/change-password")
    def change_password_form():
        if not session.get("username"):
            return redirect(url_for("login_form"))
        return render_template("change_password.html")

    @app.post("/change-password")
    def change_password_submit():
        if not session.get("username"):
            return redirect(url_for("login_form"))
        username = session["username"]
        current = request.form.get("current_password", "")
        new = request.form.get("new_password", "")
        confirm = request.form.get("confirm_password", "")
        if new != confirm:
            flash("Passwords do not match", "danger")
            return redirect(url_for("change_password_form"))
        try:
            api.change_password(username, current, new)
            flash("Password changed", "success")
        except api.ApiError as e:
            flash(str(e), "danger")
        return redirect(url_for("change_password_form"))

    @app.get("/forgot-password")
    def forgot_password_form():
        return render_template("forgot_password.html", code_verified=False)

    @app.post("/forgot-password")
    def forgot_password_submit():
        email = request.form.get("email", "").strip()
        try:
            api.forgot_password(email)
            flash("If the email exists, a reset code was sent.", "info")
        except api.ApiError as e:
            flash(str(e), "danger")
        return redirect(url_for("forgot_password_form"))

    @app.get("/reset-password")
    def reset_password_form():
        return render_template("reset_password.html")

    @app.post("/reset-password")
    def reset_password_submit():
        email = request.form.get("email", "").strip()
        token = request.form.get("reset_code", "").strip()
        new = request.form.get("new_password", "")
        confirm = request.form.get("confirm_password", "")
        if new != confirm:
            flash("Passwords do not match", "danger")
            return redirect(url_for("reset_password_form"))
        try:
            api.reset_password(email, token, new)
            flash("Password reset successful. Please login.", "success")
            return redirect(url_for("login_form"))
        except api.ApiError as e:
            flash(str(e), "danger")
            return redirect(url_for("reset_password_form"))

    # ---------- Customers ----------
    @app.get("/add-customer")
    def add_customer_form():
        if not session.get("username"):
            return redirect(url_for("login_form"))
        return render_template("add_customer.html")

    @app.post("/add-customer")
    def add_customer_submit():
        if not session.get("username"):
            return redirect(url_for("login_form"))
        full_name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip()
        phone = request.form.get("phone", "").strip()
        try:
            api.create_customer(full_name, email, phone, None)
            flash("Customer added", "success")
            return redirect(url_for("dashboard"))
        except api.ApiError as e:
            flash(str(e), "danger")
            return redirect(url_for("add_customer_form"))

    @app.get("/plans")
    def plans():
        if not session.get("username"):
            return redirect(url_for("login_form"))
        plans_list = api.list_plans()
        return render_template("plans.html", plans=plans_list)

    return app

if __name__ == "__main__":
    create_app().run(host="127.0.0.1", port=5173, debug=True)
