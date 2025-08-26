from fastapi import FastAPI, Request, Form
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles
from fastapi.responses import RedirectResponse
from typing import List
import uvicorn

from  Server.db.models.plan import Plan

isLoggedInForNavBar = False
app = FastAPI()

# Templates directory
templates = Jinja2Templates(directory="templates")

# Serve static files (CSS, JS, images)
app.mount("/static", StaticFiles(directory="static"), name="static")

#Todo: Should later be related to database.
customers = [
    {"name": "Ayelet Butman", "email": "algo1@example.com", "phone": "050-1111111"},
    {"name": "Natan Schik", "email": "hacker@gmail.com", "phone": "050-2222222"},
]

plans: List[Plan] = [
    Plan(id=1, name="Basic", upload_speed_mbps=10, download_speed_mbps=50, price=19.99),
    Plan(id=2, name="Standard", upload_speed_mbps=50, download_speed_mbps=200, price=49.99),
    Plan(id=3, name="Premium", upload_speed_mbps=100, download_speed_mbps=500, price=99.99),
]

# --- Dashboard ---

@app.get("/", name="")
def index(request: Request):
    session = {"username": "Noam"}
    return RedirectResponse(url="/login")

@app.get("/dashboard", name="dashboard")
def dashboard(request: Request):

    session = {"username": "Noam"}
    return templates.TemplateResponse("dashboard.html", {"request": request, "session": session, "customers": customers})

@app.get("/login", name="login")
def login(request: Request):
    session = {"username": "Login"}
    return templates.TemplateResponse("login.html", {"request": request, "session": session})

@app.post("/login", name="login")
def login_submit(request: Request):
    isLoggedIn = False
    print("login called")
    session = {"username": "Login"}
    #Todo: Write code for validation and verifying username ans password.
    # if succesfully logged in - do ?
    #
    return templates.TemplateResponse("dashboard.html", {"request": request, "session": session}) # invalid login attempt


@app.get("/register", name="register")
def register(request: Request):
    session = {"username": "Register"}
    return templates.TemplateResponse("register.html", {"request": request, "session": session})

@app.get("/forgot-password", name="forgot-password")
def forgot_password(request: Request):
    session = {"username": "Forgot Password"}
    return templates.TemplateResponse("forgot_password.html", {"request": request, "session": session})



@app.get("/add-customer", name="add-customer")
def add_customer(request: Request):
    session = {"username": "Add Customer"}
    return templates.TemplateResponse("add_customer.html", {"request": request, "session": session})
@app.post("/add-customer")
def add_customer_submit(
    request: Request,
    name: str = Form(...),
    email: str = Form(None),
    phone: str = Form(None)
):
    # Add to global list
    customer = {"name": name, "email": email, "phone": phone}
    customers.append(customer)

    session = {"username": "Add Customer"}
    message = f"Customer '{name}' added successfully!"
    return templates.TemplateResponse("add_customer.html", {"request": request, "session": session, "message": message})

@app.get("/change-password", name="change-password")
def change_password(request: Request):
    session = {"username": "Change Password"}
    return templates.TemplateResponse("change_password.html", {"request": request, "session": session})

@app.get("/reset-password", name="reset-password")
def reset_password(request: Request):
    session = {"username": "Reset Password"}
    return templates.TemplateResponse("reset_password.html", {"request": request, "session": session})

@app.get("/plans", name="plans")
def plans(request: Request):
    session = {"username": " Plans"}
    return templates.TemplateResponse("plans.html", {"request": request, "session": session, "plans": plans})

@app.get("/logout", name="logout")
def logout(request: Request):
    session = {"username": "Logout"}

    return templates.TemplateResponse("login.html", {"request": request,"session ":session,"message": "Successfully logged out"})



if __name__ == "__main__":
    uvicorn.run(app, host="localhost", port=8123)
