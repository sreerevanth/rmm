"""Deployment helpers."""
from pathlib import Path
from rmm_cli.tools.command_tools import run_command, check_available

def generate_dockerfile(technologies: list, port: int = 8000) -> str:
    tech = [t.lower() for t in technologies]
    is_python = any(t in tech for t in ["python","fastapi","flask","django"])
    is_node   = any(t in tech for t in ["node","react","next","express","vue"])
    if is_python:
        return f"""FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
EXPOSE {port}
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "{port}"]
"""
    if is_node:
        return f"""FROM node:20-alpine
WORKDIR /app
COPY package*.json ./
RUN npm ci --only=production
COPY . .
EXPOSE {port}
CMD ["npm", "start"]
"""
    return f"""FROM ubuntu:22.04
WORKDIR /app
COPY . .
EXPOSE {port}
CMD ["bash", "start.sh"]
"""

def generate_docker_compose(app_name: str, port: int = 8000) -> str:
    safe = app_name.lower().replace(" ", "_")[:20]
    return f"""version: "3.9"
services:
  app:
    build: .
    container_name: {safe}
    ports:
      - "{port}:{port}"
    env_file: [.env]
    restart: unless-stopped
"""

def write_deployment_files(technologies: list, port: int = 8000, app_name: str = "app") -> list:
    written = []
    Path("Dockerfile").write_text(generate_dockerfile(technologies, port), encoding="utf-8")
    written.append("Dockerfile")
    Path("docker-compose.yml").write_text(generate_docker_compose(app_name, port), encoding="utf-8")
    written.append("docker-compose.yml")
    Path("Procfile").write_text("web: python main.py\n", encoding="utf-8")
    written.append("Procfile")
    return written

def deploy_docker(image: str = "rmm-app") -> dict:
    if not check_available("docker"):
        return {"success": False, "error": "Docker not installed"}
    out, err, rc = run_command(f"docker build -t {image} . 2>&1")
    return {"success": rc == 0, "output": out, "error": err}

def deploy_vercel() -> dict:
    if not check_available("vercel"):
        return {"success": False, "error": "Run: npm i -g vercel"}
    out, err, rc = run_command("vercel --prod 2>&1", timeout=300)
    return {"success": rc == 0, "output": out, "error": err}
