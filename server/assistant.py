# from langchain_mcp_adapters.client import MultiServerMCPClient
# from langchain_ollama import ChatOllama
# from langchain.agents import create_agent
# from langchain.messages import HumanMessage

# ##
# from dotenv import load_dotenv
# import os

# import asyncio

# mcp_server_connection = MultiServerMCPClient(
#     {"assistant_mongoDB": {"transport": "sse", "url": "http://localhost:8080/sse"}}
# )


# async def mcp_prompt():
#     outils = (
#         await mcp_server_connection.get_tools()
#     )  # récupérer tous les outils utiliser dans MCP-SERVER

#     qwen = ChatOllama(model="qwen2.5:3b", temperature=0.2)

#     agentAI = create_agent(
#         tools=outils,
#         model=qwen,
#         system_prompt="answer the user question using provided tools",
#     )

#     while True:

#         query__user = input("Question:")

#         if query__user == "exite":
#             break

#         response = await agentAI.ainvoke({"messages": [HumanMessage(f"{query__user}")]})
#         print(f"Réponse: {response['messages'][-1].content}")


# if __name__ == "__main__":
#     asyncio.run(mcp_prompt())


from langchain_mcp_adapters.client import MultiServerMCPClient
from langchain_ollama import ChatOllama
from langchain.agents import create_agent
from langchain.messages import HumanMessage

##
from dotenv import load_dotenv
import os

import asyncio

from rich.console import Console
from rich.panel import Panel
from rich.prompt import Prompt
from rich.progress import (
    Progress,
    SpinnerColumn,
    TextColumn,
    BarColumn,
    TimeElapsedColumn,
)
from rich.rule import Rule
from rich.text import Text

console = Console()

mcp_server_connection = MultiServerMCPClient(
    {"assistant_mongoDB": {"transport": "sse", "url": "http://localhost:8080/sse"}}
)

system_prompt = (
    """
You are an intelligent MongoDB database assistant.

Rules:
- Always use the appropriate MCP tools to answer database questions.
- Respect the exact parameter types required by each tool.
- The limit parameter must always be an integer.
- Never pass "all", null or text values to an integer parameter.
- If a tool has a default parameter, you can omit it.
- Never invent student information.
- If a tool fails, explain the actual error instead of inventing a recovery action.
- Answer in French.
""",
)


async def mcp_prompt():
    console.print(
        Panel.fit(
            "[bold cyan]Assistant MCP + MongoDB[/bold cyan]\n"
            "[dim]Modèle :[/dim] [yellow]qwen2.5:3b[/yellow]  |  "
            "[dim]Transport :[/dim] [green]SSE (localhost:8080)[/green]\n"
            "[dim]Tapez [bold red]exite[/bold red] pour quitter.[/dim]",
            border_style="bright_blue",
            padding=(1, 2),
        )
    )

    with Progress(
        SpinnerColumn("bouncingBall", style="cyan"),
        TextColumn("[bold cyan]{task.description}[/bold cyan]"),
        BarColumn(bar_width=20),
        TimeElapsedColumn(),
        console=console,
        transient=True,
    ) as progress:
        task_init = progress.add_task(
            "Connexion au serveur MCP et chargement des outils...", total=None
        )

        outils = (
            await mcp_server_connection.get_tools()
        )  # récupérer tous les outils utiliser dans MCP-SERVER

        progress.update(task_init, description="Initialisation de l'agent Qwen...")
        qwen = ChatOllama(model="qwen2.5:3b", temperature=0.2)

        agentAI = create_agent(
            tools=outils,
            model=qwen,
            system_prompt=system_prompt,
        )
        progress.remove_task(task_init)

    console.print(
        f"[bold green]✓ Prêt[/bold green] — [dim]{len(outils)} outil(s) chargé(s) depuis [cyan]assistant_mongoDB[/cyan].[/dim]\n"
    )

    while True:
        console.print(Rule(style="dim"))
        query__user = Prompt.ask("[bold magenta]Question[/bold magenta]").strip()

        if query__user == "exite":
            console.print(
                "\n[bold yellow]Fermeture de la session. À bientôt ![/bold yellow]"
            )
            break

        with Progress(
            SpinnerColumn("dots12", style="bright_magenta"),
            TextColumn(
                "[bold magenta]Analyse et exécution des outils MongoDB...[/bold magenta]"
            ),
            BarColumn(bar_width=24, complete_style="magenta", finished_style="green"),
            TimeElapsedColumn(),
            console=console,
            transient=True,
        ) as progress:
            task_run = progress.add_task("Traitement en cours...", total=None)
            response = await agentAI.ainvoke(
                {"messages": [HumanMessage(f"{query__user}")]}
            )
            progress.remove_task(task_run)

        answer_content = response["messages"][-1].content
        console.print(
            Panel(
                Text(str(answer_content), style="white"),
                title="[bold green]Réponse[/bold green]",
                border_style="green",
                padding=(1, 2),
            )
        )


if __name__ == "__main__":
    asyncio.run(mcp_prompt())
