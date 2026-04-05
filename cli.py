import time
import requests
import uuid
import base64
import io
import matplotlib.pyplot as plt
from datetime import datetime, timezone

# The Rich library for beautiful terminal graphics
from rich.console import Console
from rich.panel import Panel
from rich.status import Status
from rich.text import Text
from rich.markdown import Markdown
from rich.layout import Layout

console = Console()
WEBHOOK_URL = "http://localhost:8000/api/v1/alerts/incoming"

def generate_dashboard_image():
    """Generates a base64 metric graph so the agent has visual context."""
    plt.figure(figsize=(6, 4))
    time_series = [10, 12, 11, 15, 20, 35, 60, 95, 99, 100, 0, 0]
    plt.plot(time_series, color='red', marker='o', linewidth=2)
    plt.title("Pod Memory Usage (%)")
    plt.ylabel("Memory %")
    plt.xlabel("Time (mins)")
    plt.grid(True)
    
    buf = io.BytesIO()
    plt.savefig(buf, format='png')
    buf.seek(0)
    plt.close()
    return base64.b64encode(buf.getvalue()).decode('utf-8')

def display_header():
    console.clear()
    header = Text("🚀 OpsNerve SRE CLI - Autonomous Terminal Agent v2.0", style="bold bright_green", justify="center")
    console.print(Panel(header, border_style="green"))
    console.print()

def trigger_agent():
    display_header()
    
    # 1. Gather Telemetry
    with Status("[bold blue]Gathering live server telemetry & visual metrics...", spinner="dots") as status:
        time.sleep(1.5) # Simulate network delay
        b64_image = generate_dashboard_image()
        
        mock_logs = """[ERROR] 2026-04-05T14:32:11Z - OutOfMemoryError: Java heap space
[FATAL] 2026-04-05T14:32:12Z - Process killed by kernel (OOMKilled)
[INFO]  2026-04-05T14:32:13Z - Pod restarted, crash loop back-off initiated"""

        payload = {
            "alert_id": f"evt-{uuid.uuid4().hex[:8]}",
            "service_name": "payment-gateway-pod",
            "severity": "CRITICAL",
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "raw_logs": mock_logs,
            "dashboard_image_b64": b64_image
        }
        console.print("[bold green]✔[/bold green] Telemetry gathered successfully.")

    console.print(Panel(mock_logs, title="[bold red]🚨 CRITICAL ALERT DETECTED", border_style="red"))
    
    # 2. Engage Multimodal AI
    with Status("[bold yellow]Agent analyzing text logs and visual graphs...", spinner="bouncingBar") as status:
        try:
            response = requests.post(WEBHOOK_URL, json=payload)
            response.raise_for_status()
            data = response.json()
        except requests.exceptions.ConnectionError:
            console.print("\n[bold red]❌ ERROR: Cannot reach FastAPI backend. Is 'python main.py' running?[/bold red]")
            return

    # 3. Display Results
    console.print("\n[bold cyan]🧠 AGENT DIAGNOSIS:[/bold cyan]")
    console.print(Panel(data['diagnosis'], border_style="cyan"))

    console.print(f"\n[bold magenta]📚 RAG KNOWLEDGE BASE MATCH:[/bold magenta] {data['runbook_used']}")

    console.print("\n[bold bright_green]⚡ PROPOSED EXECUTION PLAN:[/bold bright_green]")
    # Rich renders Markdown beautifully in the terminal
    console.print(Panel(Markdown(data['execution_plan']), border_style="bright_green"))

    # 4. Action Prompt
    console.print("\n")
    action = console.input("[bold white]Approve and execute this fix in Kubernetes? (y/n): [/bold white]")
    
    if action.lower() == 'y':
        with Status("[bold green]Applying Kubernetes patch...", spinner="line") as status:
            time.sleep(2)
            console.print("\n[bold bright_green]✅ Fix deployed successfully. Server is stabilizing.[/bold bright_green]")
    else:
        console.print("\n[bold yellow]⚠️ Execution aborted by human operator.[/bold yellow]")

if __name__ == "__main__":
    try:
        trigger_agent()
    except KeyboardInterrupt:
        console.print("\n[bold red]System exited.[/bold red]")