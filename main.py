import os
from datetime import datetime
from dotenv import load_dotenv
from tavily import TavilyClient
# Importing updated mailer functions
from mailer import send_email, format_html_section, save_report_locally, console

# Load environment variables
load_dotenv()

def run_analysis():
    """
    Main execution logic for the Daily Market Intelligence report.
    """
    console.print(f"\n[bold green]🚀 AlphaPulse Analysis Started - {datetime.now().strftime('%Y-%m-%d %H:%M')}[/bold green]")
    
    # 1. Initialize Tavily Client
    api_key = os.getenv("TAVILY_API_KEY")
    if not api_key:
        console.print("[bold red]Error: TAVILY_API_KEY not found![/bold red]")
        return
        
    client = TavilyClient(api_key=api_key)
    
    # 2. Parse recipient list
    raw_emails = os.getenv("RECEIVER_EMAIL", "")
    receiver_list = [e.strip() for e in raw_emails.split(",") if e.strip()]
    
    if not receiver_list:
        console.print("[bold red]Error: No recipients found in RECEIVER_EMAIL![/bold red]")
        return

    html_payload = ""
    
    # 3. Execution Block
    try:
        console.print("🔍 Gathering Indian Market Intelligence...")
        
        # Optimized prompt for the AI
        query = """Summarize today’s key Indian market news using inputs from Business Standard, 
        Financial Express, RBI updates, and Global market cues. 
        Cover: 1) Equity direction, 2) Bond yields/RBI stance, 3) INR/Forex, 4) Macro policy.
        Explain implications in simple terms. Concise and professional."""
        
        # Fetch AI research data
        res = client.search(
            query=query, 
            topic="finance", 
            search_depth="advanced", 
            include_answer="advanced"
        )
        
        # 4. Format the section (Passing the whole 'res' dictionary)
        html_payload = format_html_section(res)
        console.print("✅ Intelligence gathered successfully")
        
    except Exception as e:
        console.print(f"[bold red]❌ Failed to analyze market:[/bold red] {e}")

    # 5. Finalizing and Sending
    if html_payload:
        success, final_html = send_email(html_payload, receiver_list)
        if success:
            save_report_locally(final_html)
            console.print(f"[bold cyan]✨ Briefing delivered to {len(receiver_list)} recipients![/bold cyan]")
        else:
            console.print("[bold red]⚠️ Report generated but email failed to send.[/bold red]")
    else:
        console.print("[bold yellow]⚠️ No content generated. Email skipped.[/bold yellow]")

if __name__ == "__main__":
    run_analysis()