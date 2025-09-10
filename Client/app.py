import os
from flask import Flask, render_template, request, redirect, url_for, session, flash
from dotenv import load_dotenv
from services import api_client as api  # ensure services/__init__.py exists

load_dotenv()


def create_app():
    app = Flask(__name__, static_folder="static", template_folder="templates")
    app.secret_key = os.getenv("SECRET_KEY", "dev-only")

    MAX_CLIENT_ATTEMPTS = 3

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

        if "login_attempts" not in session or not isinstance(session["login_attempts"], dict):
            session["login_attempts"] = {}

        user_attempts = session["login_attempts"].get(username, 0)

        try:
            data = api.login(username, password)
            session["username"] = data.get("username")
            session["login_attempts"][username] = 0
            flash("Login successful", "success")
            return redirect(url_for("dashboard"))

        except api.ApiError as e:
            msg = str(e)

            if "user not found" in msg.lower():
                # show message but do NOT increment counter
                flash("User does not exist in the system.", "danger")
                return redirect(url_for("login_form"))

            # only count if user exists but password is wrong
            user_attempts += 1
            session["login_attempts"][username] = user_attempts
            remaining = max(0, 3 - user_attempts)

            if remaining > 0:
                flash(f"{msg}. You have {remaining} attempts left.", "danger")
            else:
                flash(f"Account {username} is temporarily locked due to multiple failed attempts.", "danger")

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
            flash("Passwords does not match", "danger")
            return redirect(url_for("change_password_form"))
        try:
            api.change_password(username, current, new)
            flash("Password changed", "success")
        except api.ApiError as e:
            error_msg = str(e).lower()
            if "password does not meet complexity requirements" in error_msg or "value error" in error_msg:
                flash("Password must contain at least 10 characters with uppercase, lowercase, number and special characters", "danger")
            elif "incorrect password" in error_msg or "current password" in error_msg:
                flash("Current password is incorrect", "danger")
            else:
                flash("password does not meet the requirements. Please try again", "danger")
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
        print("DEBUG: Accessing reset password form")
        print(f"DEBUG: Flash messages in session: {session.get('_flashes', [])}")

        # Clear messages only on initial page load (not after form submission)
        if not request.referrer or 'reset-password' not in request.referrer:
            print("DEBUG: Initial page load - clearing flash messages")
            session.pop('_flashes', None)
        else:
            print("DEBUG: Coming from form submission - keeping flash messages")

        return render_template("reset_password.html")

    @app.post("/reset-password")
    def reset_password_submit():
        email = request.form.get("email", "").strip()
        token = request.form.get("reset_code", "").strip()
        new = request.form.get("new_password", "")
        confirm = request.form.get("confirm_password", "")

        print(f"DEBUG: Reset password attempt for email: {email}")

        if new != confirm:
            print("DEBUG: Password mismatch - adding flash message")
            flash("Passwords does not match", "danger")
            return redirect(url_for("reset_password_form"))

        try:
            print("DEBUG: Calling API reset_password")
            result = api.reset_password(email, token, new)
            print("DEBUG: API call successful")
            flash("Password reset successful. Please login.", "success")
            return redirect(url_for("login_form"))

        except api.ApiError as e:
            print(f"DEBUG: API Error caught: {str(e)}")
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

        # NEW: read plan_id from the form and convert to int or None
        plan_id_raw = request.form.get("plan_id", "").strip()
        plan_id = int(plan_id_raw) if plan_id_raw.isdigit() else None

        try:
            api.create_customer(full_name, email, phone, plan_id)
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

        # Single Customer details page - for XSS stored presentation:

    @app.get("/customers/<int:customer_id>")
    def customer_detail(customer_id):
        if not session.get("username"):
            return redirect(url_for("login_form"))
        try:
            # You need an API endpoint to fetch a single customer by ID
            customer = api.get_customer(customer_id)
        except api.ApiError as e:
            flash(str(e), "danger")
            return redirect(url_for("dashboard"))

        return render_template("customer_detail.html", customer=customer)


    return app




if __name__ == "__main__":
    create_app().run(host="0.0.0.0", port=5173, debug=True)
