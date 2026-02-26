# .dockerignore
# *.pyc
# __pycache__
# .git
# .gitignore
# .env
# *.log
# tests/
# docs/
# .idea/
# .vscode/
# *.md

FROM python:3.12-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 5000

CMD ["python", "app.py"]