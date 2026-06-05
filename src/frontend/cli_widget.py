import asyncio
from prompt_toolkit import PromptSession
from prompt_toolkit.styles import Style
from rich.console import Console
from rich.markdown import Markdown
from rich.panel import Panel

class SpartanCLI:
    def __init__(self, agent_core):
        self.agent_core = agent_core
        self.console = Console()
        
        # We can add custom styling for prompt_toolkit
        self.style = Style.from_dict({
            'prompt': '#00ff00 bold',
            'user': '#ffffff',
        })
        self.session = PromptSession(style=self.style)

    def print_welcome(self):
        welcome_text = "Welcome to SpartanAI.\nType your command or 'exit' to quit."
        self.console.print(Panel(welcome_text, title="SpartanAI Terminal", border_style="green"))

    def process_input(self, user_text: str):
        # We process this synchronously here, but backend uses threading if needed.
        # Since agent_core.process_input is blocking, we just wait.
        try:
            with self.console.status("[bold cyan]SpartanAI is thinking...", spinner="dots"):
                response = self.agent_core.process_input(user_text)
            
            self.console.print(Panel(Markdown(response), title="SpartanAI", border_style="cyan"))
        except Exception as e:
            self.console.print(f"[bold red]Error:[/] {e}")

    async def run_async(self):
        self.print_welcome()
        while True:
            try:
                user_text = await self.session.prompt_async([('class:prompt', '>>> '), ('class:user', '')])
                user_text = user_text.strip()
                if not user_text:
                    continue
                if user_text.lower() in ['exit', 'quit']:
                    break
                self.process_input(user_text)
            except (EOFError, KeyboardInterrupt):
                break

    def run(self):
        asyncio.run(self.run_async())
