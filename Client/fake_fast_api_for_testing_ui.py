from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles
import uvicorn

app = FastAPI()
templates = Jinja2Templates(directory="templates")

# serve static assets (CSS, JS, Bootstrap icons if local)
app.mount("/static", StaticFiles(directory="static"), name="static")

@app.get("/", response_class=HTMLResponse)
def dashboard(request: Request):
    customers = [
        ("לקוח 1", "client1@example.com", "050-1111111", "2025-08-18"),
        ("לקוח 2", None, "050-2222222", "2025-08-17"),
    ]
    return templates.TemplateResponse(
        "dashboard.html",
        {"request": request, "session": {"username": "Noam"}, "customers": customers}
    )

# if __name__ == "__main__":
#     uvicorn.run(app, host="127.0.0.1", port=8000, reload=True)

if __name__ == '__main__':
    print(__name__ + "hello")
    uvicorn.run(app, host="localhost", port=8123)