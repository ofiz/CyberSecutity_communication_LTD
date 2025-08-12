FROM python:latest

WORKDIR /app

COPY server/ /app/

RUN pip install --no-cache-dir -r requirements.txt

CMD ["python", "main.py"]