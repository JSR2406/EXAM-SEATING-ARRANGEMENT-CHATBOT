FROM python:3.11-slim
WORKDIR /app
COPY requirements-demo.txt .
RUN pip install --no-cache-dir -r requirements-demo.txt
COPY app/__init__.py ./app/__init__.py
COPY app/main.py ./app/main.py
COPY app/seating.py ./app/seating.py
COPY app/seating_preview.py ./app/seating_preview.py
RUN useradd --system --uid 10001 demo
USER demo
ENV PYTHONDONTWRITEBYTECODE=1
EXPOSE 8000
CMD ["uvicorn","app.main:app","--host","0.0.0.0","--port","8000","--no-access-log"]
