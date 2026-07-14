"""
Ultron CLI — Entry point for `ultron` command
"""

import asyncio
import sys
from pathlib import Path
from typing import Optional
import click
from rich.console import Console
from rich.panel import Panel
from rich.syntax import Syntax
from rich.prompt import Prompt

from ..core.config import settings, load_config
from ..core.providers import provider_registry, ProviderType
from ..agents.react_agent import ReActAgent, TaskComplexity
from ..agents.multi_agent import MultiAgentOrchestrator
from ..retrieval.indexer import get_indexer
from ..observability.tracer import init_tracing
from ..utils.path import resolve_path


console = Console()


@click.group(invoke_without_command=True)
@click.version_option(version="1.0.0", prog_name="ultron")
@click.option(
    "--workspace", "-w",
    type=click.Path(exists=True, file_okay=False, dir_okay=True),
    default=".",
    help="Workspace root directory",
)
@click.option(
    "--provider", "-p",
    type=click.Choice([p.value for p in ProviderType]),
    default=None,
    help="Force specific provider",
)
@click.option(
    "--model", "-m",
    type=str,
    default=None,
    help="Force specific model (provider:model_id)",
)
@click.option(
    "--complexity", "-c",
    type=click.Choice([c.value for c in TaskComplexity]),
    default="moderate",
    help="Task complexity hint",
)
@click.option(
    "--verbose", "-v",
    is_flag=True,
    help="Verbose output",
)
@click.option(
    "--multi-agent/--single-agent",
    default=True,
    help="Use multi-agent orchestration",
)
@click.pass_context
def cli(
    ctx: click.Context,
    workspace: str,
    provider: Optional[str],
    model: Optional[str],
    complexity: str,
    verbose: bool,
    multi_agent: bool,
):
    """Ultron — Hybrid CLI AI Agent (Claude Code + Hermes Agent)"""
    ctx.ensure_object(dict)
    ctx.obj["workspace"] = resolve_path(workspace)
    ctx.obj["provider"] = ProviderType(provider) if provider else None
    ctx.obj["model"] = model
    ctx.obj["complexity"] = TaskComplexity(complexity)
    ctx.obj["verbose"] = verbose
    ctx.obj["multi_agent"] = multi_agent
    
    # Initialize config
    load_config(ctx.obj["workspace"])
    
    # Initialize tracing
    if settings.langsmith_api_key:
        init_tracing()
    
    if ctx.invoked_subcommand is None:
        # No subcommand — start interactive REPL
        asyncio.run(run_interactive(ctx.obj))


@cli.command()
@click.argument("prompt", required=True)
@click.pass_context
def run(ctx: click.Context, prompt: str):
    """Run a single prompt and exit"""
    asyncio.run(run_single(ctx.obj, prompt))


@cli.command()
@click.pass_context
def index(ctx: click.Context):
    """Index the codebase for retrieval"""
    asyncio.run(run_index(ctx.obj["workspace"]))


@cli.command()
@click.pass_context
def providers(ctx: click.Context):
    """List available providers and models"""
    run_providers()


@cli.command()
@click.pass_context
def tools(ctx: click.Context):
    """List available tools"""
    run_tools()


@cli.command()
@click.option("--host", default="127.0.0.1")
@click.option("--port", default=8080)
@click.pass_context
def serve(ctx: click.Context, host: str, port: int):
    """Run Ultron as a local API server"""
    asyncio.run(run_server(host, port))


@cli.command()
@click.pass_context
def doctor(ctx: click.Context):
    """Run health checks"""
    asyncio.run(run_doctor(ctx.obj["workspace"]))


async def run_interactive(config: dict):
    """Interactive REPL mode"""
    workspace = config["workspace"]
    
    console.print(Panel.fit(
        "[bold cyan]Ultron[/bold cyan] — Hybrid CLI AI Agent\n"
        f"Workspace: [green]{workspace}[/green]\n"
        f"Mode: {'Multi-Agent' if config['multi_agent'] else 'Single-Agent'}\n"
        "Type 'exit' or 'quit' to leave. Type '/help' for commands.",
        title="Welcome",
        border_style="cyan",
    ))
    
    # Initialize indexer
    indexer = get_indexer(str(workspace))
    await indexer.initialize()
    
    # Create agent
    if config["multi_agent"]:
        agent = MultiAgentOrchestrator()
    else:
        agent = ReActAgent()
    
    session_id = "interactive"
    
    while True:
        try:
            user_input = Prompt.ask("\n[bold cyan]ultron>[/bold cyan]")
            
            if user_input.lower() in ("exit", "quit", "q"):
                console.print("[yellow]Goodbye![/yellow]")
                break
            
            if user_input.startswith("/"):
                await handle_slash_command(user_input, agent, indexer, config)
                continue
            
            # Show thinking indicator
            with console.status("[bold green]Thinking...[/bold green]", spinner="dots"):
                if config["multi_agent"]:
                    response = await agent.run(user_input, config["complexity"])
                else:
                    response = await agent.run(user_input, config["complexity"], session_id)
            
            # Display response
            display_response(response, config["verbose"])
            
        except KeyboardInterrupt:
            console.print("\n[yellow]Interrupted. Type 'exit' to quit.[/yellow]")
        except Exception as e:
            console.print(f"[red]Error: {e}[/red]")


async def run_single(config: dict, prompt: str):
    """Single-shot execution"""
    workspace = config["workspace"]
    
    indexer = get_indexer(str(workspace))
    await indexer.initialize()
    
    if config["multi_agent"]:
        agent = MultiAgentOrchestrator()
    else:
        agent = ReActAgent()
    
    with console.status("[bold green]Processing...[/bold green]", spinner="dots"):
        response = await agent.run(prompt, config["complexity"])
    
    display_response(response, config["verbose"])


async def run_index(workspace: Path):
    """Index codebase"""
    console.print(f"[cyan]Indexing codebase at {workspace}...[/cyan]")
    indexer = get_indexer(str(workspace))
    await indexer.initialize()
    count = await indexer.reindex()
    console.print(f"[green]Indexed {count} files successfully![/green]")


def run_providers():
    """List providers and models"""
    console.print("[bold]Available Providers:[/bold]\n")
    for provider in provider_registry._providers.values():
        console.print(f"  [cyan]{provider.provider_type.value}[/cyan]")
        for model in provider.available_models:
            caps = ", ".join(c.value for c in model.capabilities)
            cost = f"${model.cost_per_1k_input:.4f}/${model.cost_per_1k_output:.4f} per 1k" if model.cost_per_1k_input > 0 else "Free"
            console.print(f"    • {model.display_name} ({model.model_id})")
            console.print(f"      Context: {model.context_window:,} | {caps} | {cost}")


def run_tools():
    """List tools"""
    from ..tools.registry import tool_registry
    console.print("[bold]Available Tools:[/bold]\n")
    for meta in tool_registry.list_tools():
        tags = []
        if meta.requires_confirmation: tags.append("⚠ confirm")
        if meta.dangerous: tags.append("⚡ dangerous")
        if meta.sandbox_required: tags.append("🔒 sandbox")
        tag_str = " [" + ", ".join(tags) + "]" if tags else ""
        console.print(f"  [cyan]{meta.name}[/cyan]{tag_str}")
        console.print(f"    {meta.description}")


async def run_server(host: str, port: int):
    """Run API server"""
    console.print(f"[cyan]Starting Ultron API server on {host}:{port}...[/cyan]")
    # TODO: Implement FastAPI server
    console.print("[yellow]Not yet implemented[/yellow]")


async def run_doctor(workspace: Path):
    """Health checks"""
    console.print("[bold]Ultron Health Check[/bold]\n")
    
    # Check providers
    console.print("[cyan]Providers:[/cyan]")
    for provider in provider_registry._providers.values():
        healthy = await provider.health_check()
        status = "[green]✓[/green]" if healthy else "[red]✗[/red]"
        console.print(f"  {status} {provider.provider_type.value}")
    
    # Check indexer
    console.print("\n[cyan]Indexer:[/cyan]")
    indexer = get_indexer(str(workspace))
    await indexer.initialize()
    console.print(f"  [green]✓[/green] Ready: {indexer.is_ready()}")
    
    # Check workspace
    console.print(f"\n[cyan]Workspace:[/cyan] {workspace}")
    console.print(f"  [green]✓[/green] Exists: {workspace.exists()}")
    console.print(f"  [green]✓[/green] Writable: {workspace.is_dir() and (workspace / '.ultron').exists() or os.access(workspace, os.W_OK)}")


def display_response(response, verbose: bool):
    """Format and display agent response"""
    if response.response_type == "code_changes":
        console.print(Panel(
            f"[bold]{response.summary}[/bold]\n\n"
            f"Changes: {len(response.changes)} file(s)",
            title="Code Changes",
            border_style="green",
        ))
        for change in response.changes:
            console.print(f"\n[cyan]📝 {change.file_path}[/cyan]")
            console.print(f"   {change.description}")
            if verbose:
                syntax = Syntax(change.diff, "diff", theme="monokai", line_numbers=True)
                console.print(syntax)
        
        if response.commands_run:
            console.print("\n[bold]Commands Run:[/bold]")
            for cmd in response.commands_run:
                console.print(f"  $ {cmd}")
        
        if response.tests_run:
            console.print("\n[bold]Tests Run:[/bold]")
            for test in response.tests_run:
                console.print(f"  ✓ {test}")
    
    elif response.response_type == "answer":
        console.print(Panel(
            response.summary,
            title="Answer",
            border_style="blue",
        ))
    
    elif response.response_type == "error":
        console.print(Panel(
            response.summary,
            title="Error",
            border_style="red",
        ))
    
    if response.next_steps:
        console.print("\n[bold]Next Steps:[/bold]")
        for step in response.next_steps:
            console.print(f"  → {step}")


async def handle_slash_command(cmd: str, agent, indexer, config: dict):
    """Handle /commands in REPL"""
    parts = cmd[1:].split()
    command = parts[0].lower()
    args = parts[1:]
    
    if command == "help":
        console.print("""
[bold]Available Commands:[/bold]
  /help           — Show this help
  /index          — Reindex codebase
  /providers      — List providers
  /tools          — List tools
  /clear          — Clear conversation history
  /model <name>   — Switch model
  /complexity <c> — Set complexity (trivial/simple/moderate/complex/critical)
  /multi          — Toggle multi-agent mode
  /config         — Show current config
        """)
    elif command == "index":
        count = await indexer.reindex()
        console.print(f"[green]Reindexed {count} files[/green]")
    elif command == "providers":
        run_providers()
    elif command == "tools":
        run_tools()
    elif command == "clear":
        if hasattr(agent, 'memory'):
            agent.memory.clear()
        console.print("[green]History cleared[/green]")
    elif command == "model" and args:
        config["model"] = args[0]
        console.print(f"[green]Model set to: {args[0]}[/green]")
    elif command == "complexity" and args:
        try:
            config["complexity"] = TaskComplexity(args[0])
            console.print(f"[green]Complexity set to: {args[0]}[/green]")
        except ValueError:
            console.print(f"[red]Invalid complexity. Use: trivial, simple, moderate, complex, critical[/red]")
    elif command == "multi":
        config["multi_agent"] = not config["multi_agent"]
        console.print(f"[green]Multi-agent mode: {'ON' if config['multi_agent'] else 'OFF'}[/green]")
    elif command == "config":
        console.print(f"Workspace: {config['workspace']}")
        console.print(f"Multi-agent: {config['multi_agent']}")
        console.print(f"Complexity: {config['complexity'].value}")
        console.print(f"Model: {config.get('model', 'auto')}")
    else:
        console.print(f"[red]Unknown command: {command}. Type /help for help.[/red]")


# Entry point for `python -m ultron`
def main():
    cli(obj={})


if __name__ == "__main__":
    main()