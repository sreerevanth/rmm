"""RMM — Revanth Multi-Model Orchestration — Main CLI"""
import asyncio
import sys
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rmm_cli.config import Config
from rmm_cli.router import ModelRouter
from rmm_cli.context import ContextManager
from rmm_cli.exceptions import NoProviderError, RMMError
from rmm_cli.logger import get_logger
from rmm_cli.agents.planner_agent import PlannerAgent
from rmm_cli.agents.coder_agent import CoderAgent
from rmm_cli.agents.file_agent import FileAgent
from rmm_cli.agents.terminal_agent import TerminalAgent
from rmm_cli.agents.deploy_agent import DeployAgent
from rmm_cli.agents.review_agent import ReviewAgent
from rmm_cli.tools.git_tools import (
    git_init, git_add, git_commit, git_push, git_status,
    git_log, git_clone, git_add_commit_push, is_git_repo
)
from rmm_cli.tools.test_tools import run_pytest, discover_test_files
from rmm_cli.tools.dependency_tools import install_dependencies, install_requirements_file
from rmm_cli.tools.command_tools import run_command

console = Console()
logger = get_logger(__name__)

BANNER = """[bold cyan]
██████╗ ███╗   ███╗███╗   ███╗
██╔══██╗████╗ ████║████╗ ████║
██████╔╝██╔████╔██║██╔████╔██║
██╔══██╗██║╚██╔╝██║██║╚██╔╝██║
██║  ██║██║ ╚═╝ ██║██║ ╚═╝ ██║
╚═╝  ╚═╝╚═╝     ╚═╝╚═╝     ╚═╝[/bold cyan]"""

HELP = """
[bold white]Available Commands:[/bold white]

  [cyan]build[/cyan] <description>      Build a full software project
  [cyan]create[/cyan] <description>     Create files, modules, or components
  [cyan]debug[/cyan] [path]             Debug a repository or file
  [cyan]deploy[/cyan] [target]          Deploy the application
  [cyan]test[/cyan] [path]              Generate and run tests
  [cyan]review[/cyan] [path]            Code review and suggestions

  [cyan]git init[/cyan]                 Initialise a git repo
  [cyan]git status[/cyan]               Show working tree status
  [cyan]git add[/cyan]                  Stage all changes
  [cyan]git commit[/cyan] <message>     Commit staged changes
  [cyan]git push[/cyan]                 Push to remote
  [cyan]git log[/cyan]                  Show recent commits
  [cyan]git clone[/cyan] <url>          Clone a repository

  [cyan]install[/cyan] <packages>       Install pip/npm packages
  [cyan]run[/cyan] <command>            Execute a shell command
  [cyan]history[/cyan]                  Show task history this session
  [cyan]config[/cyan]                   Show configuration
  [cyan]help[/cyan]                     Show this help
  [cyan]exit[/cyan] / [cyan]quit[/cyan]               Exit RMM

[dim]You can also type any natural language task directly.[/dim]
"""


class RMMOrchestrator:
    def __init__(self, config: Config, router: ModelRouter, ctx: ContextManager):
        self.config = config
        self.router = router
        self.ctx = ctx
        self.agents = {
            "planner":  PlannerAgent(router, config),
            "coder":    CoderAgent(router, config),
            "file":     FileAgent(router, config),
            "terminal": TerminalAgent(router, config),
            "deploy":   DeployAgent(router, config),
            "review":   ReviewAgent(router, config),
        }

    async def process(self, task: str):
        """Main task pipeline: plan → execute (parallel) → review → deploy."""
        console.print(f"\n[dim]Task: {task}[/dim]\n")
        max_retries = self.config.get("max_retries", 3)

        # ── 1. Plan ────────────────────────────────────────────────────────────
        with console.status("[bold cyan]planner_agent  →  analyzing task...[/bold cyan]"):
            try:
                plan = await self.agents["planner"].plan(task)
            except Exception as e:
                console.print(f"[red]✗  Planner failed: {e}[/red]")
                return

        console.print(f"[green]✔[/green] [bold]Plan ready[/bold]  ({plan.get('task_type','?')}) — {len(plan.get('steps',[]))} steps")
        for i, s in enumerate(plan.get("steps", []), 1):
            console.print(f"  [dim]{i}.[/dim] {s}")
        if plan.get("technologies"):
            console.print(f"  [dim]Tech:[/dim] {', '.join(plan['technologies'])}")
        console.print()

        # ── 2. Execute + Review loop ───────────────────────────────────────────
        results = {}
        success = False
        review_score = 0

        for attempt in range(1, max_retries + 1):
            try:
                with console.status(f"[bold cyan]Executing agents (attempt {attempt}/{max_retries})...[/bold cyan]"):
                    code_r, file_r, term_r = await asyncio.gather(
                        self.agents["coder"].generate(plan, task),
                        self.agents["file"].execute(plan, task),
                        self.agents["terminal"].execute(plan, task),
                        return_exceptions=True,
                    )

                results = {
                    "files":    code_r    if isinstance(code_r,  dict) else {},
                    "file_ops": file_r    if isinstance(file_r,  dict) else {},
                    "terminal": term_r    if isinstance(term_r,  dict) else {},
                }

                # Print per-agent summaries
                if isinstance(code_r, dict):
                    written = code_r.get("written", [])
                    if written:
                        console.print(f"  [green]✔[/green] coder_agent    → {len(written)} file(s) written")
                if isinstance(file_r, dict):
                    dirs = file_r.get("directories_created", [])
                    if dirs:
                        console.print(f"  [green]✔[/green] file_agent     → {len(dirs)} director{'y' if len(dirs)==1 else 'ies'} created")
                if isinstance(term_r, dict):
                    cmds = term_r.get("commands_run", [])
                    errs = term_r.get("errors", [])
                    if cmds:
                        console.print(f"  [green]✔[/green] terminal_agent → {len(cmds)} command(s) run")
                    if errs:
                        for e in errs[:3]:
                            console.print(f"  [yellow]⚠[/yellow]  terminal error: {e}")

                console.print()

                with console.status("[bold cyan]review_agent  →  validating output...[/bold cyan]"):
                    review = await self.agents["review"].review(results, plan, task)

                review_score = review.get("score", 0)

                if review.get("passed"):
                    console.print(f"[green]✔[/green] Review passed  (score: {review_score}/100)")
                    if review.get("suggestions"):
                        console.print(f"  [dim]Suggestions: {review['suggestions'][0]}[/dim]")
                    success = True
                    break
                else:
                    console.print(f"[yellow]⚠[/yellow]  Review failed (attempt {attempt}/{max_retries})")
                    console.print(f"  [dim]Feedback: {review.get('feedback', '')[:120]}[/dim]")
                    if review.get("issues"):
                        for iss in review["issues"][:3]:
                            console.print(f"  [dim]• {iss}[/dim]")
                    if attempt < max_retries:
                        console.print("[dim]  Replanning and retrying...[/dim]\n")
                        with console.status("[dim]planner_agent → replanning...[/dim]"):
                            plan = await self.agents["planner"].replan(task, review.get("feedback",""))

            except RMMError as e:
                console.print(f"[red]✗  {e}[/red]")
                logger.error(str(e))
                if attempt == max_retries:
                    break
            except Exception as e:
                console.print(f"[red]✗  Unexpected error (attempt {attempt}): {e}[/red]")
                logger.exception(e)
                if attempt == max_retries:
                    break

        # ── 3. Deploy if requested ─────────────────────────────────────────────
        if success and plan.get("needs_deployment") or any(
            w in task.lower() for w in ["deploy", "launch", "publish"]
        ):
            console.print()
            with console.status("[bold cyan]deploy_agent  →  deploying...[/bold cyan]"):
                try:
                    dr = await self.agents["deploy"].deploy(results, plan)
                    if dr.get("success"):
                        console.print(f"[green]✔[/green] Deployed  →  {dr.get('url', 'done')}")
                    else:
                        console.print(f"[yellow]⚠[/yellow]  Deploy issue: {dr.get('error', '')}")
                except Exception as e:
                    console.print(f"[yellow]⚠[/yellow]  Deploy skipped: {e}")

        # ── 4. Record in context ───────────────────────────────────────────────
        routing = self.router.route(task)
        all_written = (
            results.get("files", {}).get("written", []) +
            results.get("file_ops", {}).get("files_written", [])
        )
        self.ctx.add_task(
            task=task,
            task_type=plan.get("task_type", "other"),
            provider=routing["provider"],
            model=routing["model"],
            files_written=all_written,
            success=success,
            review_score=review_score,
        )

        console.print()
        if success:
            console.print("[bold green]✔ Task complete.[/bold green]")
            if all_written:
                console.print(f"  [dim]Files: {', '.join(all_written[:5])}{'...' if len(all_written)>5 else ''}[/dim]")
        else:
            console.print("[bold red]✗ Task did not fully complete. Check logs/rmm.log for details.[/bold red]")


# ── Git subcommand handler ─────────────────────────────────────────────────────

async def handle_git(args: list):
    sub = args[0].lower() if args else "status"
    rest = args[1:] if len(args) > 1 else []

    if sub == "init":
        r = git_init()
        console.print("[green]✔[/green] " + r["output"] if r["success"] else f"[red]✗[/red] {r['error']}")
    elif sub == "status":
        s = git_status()
        console.print(s or "[dim]Nothing to show[/dim]")
    elif sub == "add":
        r = git_add()
        console.print("[green]✔[/green] All changes staged" if r["success"] else f"[red]✗[/red] {r['error']}")
    elif sub == "commit":
        msg = " ".join(rest) if rest else "RMM commit"
        r = git_commit(msg)
        console.print("[green]✔[/green] " + r["output"] if r["success"] else f"[red]✗[/red] {r['error']}")
    elif sub == "push":
        r = git_push()
        console.print("[green]✔[/green] Pushed" if r["success"] else f"[red]✗[/red] {r['error']}")
    elif sub == "log":
        entries = git_log(n=10)
        if entries:
            for e in entries:
                console.print(f"  [dim]{e}[/dim]")
        else:
            console.print("[dim]No commits yet[/dim]")
    elif sub == "clone":
        if not rest:
            console.print("[red]Usage: git clone <url>[/red]")
            return
        r = git_clone(rest[0])
        console.print("[green]✔[/green] Cloned" if r["success"] else f"[red]✗[/red] {r['error']}")
    elif sub in ("commit-push", "cp"):
        msg = " ".join(rest) if rest else "RMM commit"
        r = git_add_commit_push(msg)
        console.print("[green]✔[/green] Committed and pushed" if r["success"] else f"[red]✗[/red] {r['error']}")
    else:
        # Pass unknown git subcommands directly to shell
        out, err, rc = run_command(f"git {' '.join(args)}")
        if out: console.print(out)
        if err: console.print(f"[dim]{err}[/dim]")


# ── Test subcommand handler ────────────────────────────────────────────────────

async def handle_test(args: list):
    path = args[0] if args else "."
    console.print(f"[cyan]Running tests in:[/cyan] {path}")
    files = discover_test_files(path)
    if not files:
        console.print("[yellow]No test files found.[/yellow]")
        return
    console.print(f"[dim]Found {len(files)} test file(s)[/dim]")
    with console.status("[cyan]Running pytest...[/cyan]"):
        result = run_pytest(path)
    if result["success"]:
        console.print("[green]✔[/green] Tests passed")
    else:
        console.print("[red]✗[/red]  Tests failed")
    if result["output"]:
        console.print(result["output"])


# ── Install subcommand handler ─────────────────────────────────────────────────

async def handle_install(args: list):
    if not args:
        # Try requirements.txt
        result = install_requirements_file()
        if result["success"]:
            console.print("[green]✔[/green] requirements.txt installed")
        else:
            console.print(f"[red]✗[/red]  {result['error']}")
        return

    # Detect manager hint
    if args[0] in ("npm", "yarn", "pip"):
        manager = args[0]
        packages = args[1:]
    else:
        manager = "pip"
        packages = args

    if not packages:
        console.print("[red]Usage: install <package1> [package2] ...[/red]")
        return

    with console.status(f"[cyan]Installing {' '.join(packages)} via {manager}...[/cyan]"):
        result = install_dependencies(packages, manager)

    if result["success"]:
        console.print(f"[green]✔[/green] Installed: {', '.join(packages)}")
    else:
        console.print(f"[red]✗[/red]  Install failed: {result['error']}")


# ── History display ────────────────────────────────────────────────────────────

def show_history(ctx: ContextManager):
    tasks = ctx.get_recent_tasks(10)
    if not tasks:
        console.print("[dim]No tasks this session.[/dim]")
        return
    t = Table(title="Session History", show_header=True)
    t.add_column("#",       style="dim",    width=3)
    t.add_column("Task",    style="white",  max_width=45)
    t.add_column("Type",    style="cyan",   width=10)
    t.add_column("Provider",style="yellow", width=12)
    t.add_column("Score",   style="green",  width=7)
    t.add_column("Status",  style="white",  width=7)
    for i, r in enumerate(tasks, 1):
        status = "[green]✔[/green]" if r.success else "[red]✗[/red]"
        t.add_row(str(i), r.task[:45], r.task_type, r.provider,
                  str(r.review_score), status)
    console.print(t)


# ── CLI REPL ──────────────────────────────────────────────────────────────────

async def run_cli():
    console.print(BANNER)
    console.print("[bold white]Revanth Multi-Model Orchestration (RMM)[/bold white]")
    console.print("[dim]Multi-Model AI Coding Agent[/dim]\n")
    console.print("[dim]Initializing system...[/dim]\n")

    config = Config()
    config.load()
    router = ModelRouter(config)
    ctx = ContextManager()

    steps = [
        ("loading providers",     config.providers_loaded),
        ("loading agents",        True),
        ("loading router",        True),
        ("loading tools",         True),
        ("loading configuration", True),
    ]
    for label, ok in steps:
        icon = "[green]✔[/green]" if ok else "[yellow]⚠[/yellow] "
        note = "" if ok else " [dim](limited — add API keys)[/dim]"
        console.print(f"{icon} {label}{note}")

    console.print()
    console.print("[bold green]RMM ready.[/bold green]\n")

    orchestrator = RMMOrchestrator(config, router, ctx)

    while True:
        try:
            user_input = console.input("[bold cyan]RMM[/bold cyan] [dim]>[/dim] ").strip()
        except (KeyboardInterrupt, EOFError):
            console.print("\n[dim]Goodbye.[/dim]")
            break

        if not user_input:
            continue

        parts = user_input.split()
        cmd   = parts[0].lower()
        args  = parts[1:]
        rest  = " ".join(args)

        # ── Built-in commands ──────────────────────────────────────────────────
        if cmd in ("exit", "quit", "q"):
            console.print("[dim]Goodbye.[/dim]")
            break

        elif cmd == "help":
            console.print(HELP)

        elif cmd == "config":
            console.print(config.display())

        elif cmd == "history":
            show_history(ctx)

        elif cmd == "git":
            await handle_git(args)

        elif cmd == "test":
            await handle_test(args)

        elif cmd == "install":
            await handle_install(args)

        elif cmd == "run":
            if not rest:
                console.print("[red]Usage: run <shell command>[/red]")
                continue
            out, err, rc = run_command(rest)
            if out: console.print(out)
            if err: console.print(f"[dim]{err}[/dim]")

        # ── Natural language / AI tasks ────────────────────────────────────────
        else:
            await orchestrator.process(user_input)


def main():
    try:
        asyncio.run(run_cli())
    except KeyboardInterrupt:
        Console().print("\n[dim]Interrupted. Goodbye.[/dim]")
        sys.exit(0)


if __name__ == "__main__":
    main()
