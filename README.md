# RMM — Revanth Multi-Model Orchestration

RMM is a **multi-model AI coding agent CLI** that orchestrates multiple AI providers to plan, generate, debug, and deploy software projects.
It combines autonomous agents, model routing, and developer tools into a single command-line workflow.

---

## ✨ Features

* **Multi-Model Routing**
  Automatically selects the best model for a task.

* **Autonomous AI Agents**
  Planner, coder, file manager, terminal executor, deploy agent, and reviewer.

* **Developer CLI Interface**
  Clean interactive shell similar to tools like Claude Code and Ollama.

* **Project Generation**
  Create full software projects from natural language prompts.

* **Tool Execution System**
  Write files, run commands, install dependencies, and manage projects.

* **Model Provider Support**

  * Gemini
  * Groq
  * DeepSeek
  * HuggingFace
  * Ollama (local models)

---

## 🧠 Architecture

```
User Command
     │
     ▼
 Planner Agent
     │
     ▼
 Model Router
     │
 ┌───────────────┬───────────────┬───────────────┐
 ▼               ▼               ▼
Coder Agent   File Agent     Terminal Agent
     │
     ▼
 Review Agent
     │
     ▼
 Deploy Agent
```

Agents collaborate using tools to complete software tasks autonomously.

---

## 🚀 Example

Start the CLI:

```bash
python -m rmm_cli.main
```

Example command:

```
RMM > build a fullstack todo app with React and FastAPI
```

RMM will:

1. Generate a project plan
2. Create folders and files
3. Write backend and frontend code
4. Install dependencies
5. Prepare the project for execution

---

## 📦 Installation

Clone the repository:

```bash
git clone https://github.com/sreerevanth/rmm.git
cd rmm
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Run RMM:

```bash
python -m rmm_cli.main
```

---

## ⚙️ Configuration

RMM uses environment variables for API keys.

Create a `.env` file:

```
GEMINI_API_KEY=your_key
GROQ_API_KEY=your_key
DEEPSEEK_API_KEY=your_key
HF_API_KEY=your_key
```

---

## 🧩 Project Structure

```
rmm/
│
├─ rmm_cli/
│  ├─ main.py
│  ├─ router.py
│  ├─ config.py
│  ├─ logger.py
│  │
│  ├─ agents/
│  ├─ providers/
│  └─ tools/
│
├─ installer/
├─ configs/
├─ start_rmm.bat
└─ requirements.txt
```

---

## 🛠 Supported Providers

| Provider    | Purpose              |
| ----------- | -------------------- |
| Gemini      | Frontend / reasoning |
| Groq        | Fast inference       |
| DeepSeek    | Backend logic        |
| HuggingFace | Code models          |
| Ollama      | Local LLM execution  |

---

## 📌 Roadmap

* Parallel multi-agent execution
* GitHub repository automation
* Deployment pipelines
* Web dashboard interface
* Plugin system for tools

---

## 🤝 Contributing

Contributions are welcome.
Open issues or submit pull requests to improve RMM.

---

## 📄 License

MIT License

---

## 👨‍💻 Author

**Revanth**

RMM is an experimental project exploring **multi-model AI orchestration for autonomous software development.**
