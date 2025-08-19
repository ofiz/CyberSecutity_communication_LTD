from fastapi import FastAPI, Request
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles
import uvicorn

app = FastAPI()

# Templates directory
templates = Jinja2Templates(directory="templates")

# Serve static files (CSS, JS, images)
app.mount("/static", StaticFiles(directory="static"), name="static")


# --- Dashboard ---
@app.get("/")
def dashboard(request: Request):
    customers = [
        {"name": "לקוח 1", "email": "client1@example.com", "phone": "050-1111111", "date": "2025-08-18"},
        {"name": "לקוח 2", "email": None, "phone": "050-2222222", "date": "2025-08-17"},
    ]
    session = {"username": "Noam"}
    return templates.TemplateResponse("dashboard.html", {"request": request, "session": session, "customers": customers})

@app.get("/add-customer", name="add_customer")
def add_customer(request: Request):
    return templates.TemplateResponse("add_customer.html", {"request": request})

@app.get("/change-password", name="change_password")
def change_password(request: Request):
    return templates.TemplateResponse("change_password.html", {"request": request})

@app.get("/logout", name="logout")
def logout(request: Request):
    # כאן את יכולה לאפס session או למחוק cookies בעתיד
    return templates.TemplateResponse("login.html", {"request": request, "message": "התנתקת בהצלחה"})



if __name__ == "__main__":
    uvicorn.run(app, host="localhost", port=8123)
