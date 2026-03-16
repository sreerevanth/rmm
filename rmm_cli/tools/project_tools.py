"""Project scaffolding."""
from pathlib import Path

def generate_project_structure(name: str, project_type: str, technologies: list) -> dict:
    tech = [t.lower() for t in technologies]
    if project_type == "backend" or any(t in tech for t in ["fastapi","flask","django"]):
        return _python_backend(name, tech)
    if project_type == "frontend" or any(t in tech for t in ["react","vue","next"]):
        return _frontend(name, tech)
    if project_type == "fullstack":
        out = {}
        out.update(_python_backend(name + "/backend", tech))
        out.update(_frontend(name + "/frontend", tech))
        return out
    return _generic(name)

def _python_backend(name, tech):
    base = name.replace(" ", "_").lower()
    deps = ["fastapi", "uvicorn", "pydantic", "python-dotenv"]
    if "sqlalchemy" in tech: deps += ["sqlalchemy", "alembic"]
    return {
        f"{base}/requirements.txt": "\n".join(deps) + "\n",
        f"{base}/main.py": '''"""Main application."""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(title="API", version="1.0.0")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

@app.get("/")
async def root():
    return {"status": "ok"}

@app.get("/health")
async def health():
    return {"status": "healthy"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
''',
        f"{base}/.env.example": "DATABASE_URL=sqlite:///./app.db\nSECRET_KEY=change_me\n",
        f"{base}/.gitignore": "__pycache__/\n*.pyc\n.env\n.venv/\n",
    }

def _frontend(name, tech):
    base = name.replace(" ", "_").lower()
    if "react" in tech or "next" in tech:
        return {
            f"{base}/package.json": '{"name":"frontend","version":"1.0.0","dependencies":{"react":"^18.2.0","react-dom":"^18.2.0","react-scripts":"5.0.1"},"scripts":{"start":"react-scripts start","build":"react-scripts build"}}\n',
            f"{base}/src/App.jsx": 'import React from "react";\nexport default function App() { return <div><h1>Hello from RMM</h1></div>; }\n',
            f"{base}/src/index.jsx": 'import React from "react";\nimport ReactDOM from "react-dom/client";\nimport App from "./App";\nReactDOM.createRoot(document.getElementById("root")).render(<App/>);\n',
            f"{base}/public/index.html": '<!DOCTYPE html><html><head><meta charset="UTF-8"/><title>App</title></head><body><div id="root"></div></body></html>\n',
        }
    return {
        f"{base}/index.html": '<!DOCTYPE html><html><head><meta charset="UTF-8"/><title>App</title><link rel="stylesheet" href="styles.css"/></head><body><h1>Hello</h1><script src="app.js"></script></body></html>\n',
        f"{base}/styles.css": "*{box-sizing:border-box;margin:0;padding:0}\n",
        f"{base}/app.js": "console.log(\'App loaded\');\n",
    }

def _generic(name):
    base = name.replace(" ", "_").lower()
    return {
        f"{base}/main.py": 'if __name__ == "__main__":\n    print("Hello from RMM")\n',
        f"{base}/requirements.txt": "# Add dependencies\n",
        f"{base}/.gitignore": "__pycache__/\n*.pyc\n.env\n",
    }
