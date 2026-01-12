import os
import smtplib
from datetime import datetime
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from rich.console import Console

console = Console()

def save_report_locally(html_content):
    """Saves the generated HTML to a local folder for artifacts."""
    if not os.path.exists("reports"):
        os.makedirs("reports")
    filename = f"reports/market_intel_{datetime.now().strftime('%Y-%m-%d_%H-%M')}.html"
    with open(filename, "w", encoding="utf-8") as f:
        f.write(html_content)
    return filename

def format_html_section(data):
    """Formats the market summary and source links into professional HTML."""
    summary = data.get('answer', 'Market summary currently unavailable.')
    sources = data.get('results', [])
    
    # Format the summary text to handle newlines from AI correctly in HTML
    formatted_summary = summary.replace('\n', '<br>')

    section = f"""
    <div style="margin-bottom: 30px; font-family: 'Segoe UI', Roboto, Helvetica, Arial, sans-serif;">
        <h2 style="color: #1e293b; font-size: 1.25rem; border-left: 4px solid #3b82f6; padding-left: 12px; margin-bottom: 15px;">
            Daily Market Intelligence
        </h2>
        
        <div style="background-color: #f8fafc; border-radius: 8px; padding: 20px; color: #334155; line-height: 1.7; font-size: 1rem; border: 1px solid #e2e8f0;">
            {formatted_summary}
        </div>

        <div style="margin-top: 20px;">
            <p style="font-size: 0.85rem; font-weight: bold; color: #64748b; margin-bottom: 10px; text-transform: uppercase; letter-spacing: 0.05em;">
                Verified Sources & References:
            </p>
    """
    
    for res in sources[:4]:  # Show top 4 sources
        section += f"""
            <div style="margin-bottom: 8px;">
                <a href="{res['url']}" style="color: #3b82f6; text-decoration: none; font-size: 0.9rem;">
                    • {res['title'][:80]}...
                </a>
            </div>
        """
    
    section += "</div></div>"
    return section

def send_email(html_payload, receiver_list):
    """Sends the compiled market report to the list of recipients."""
    sender = os.getenv("SENDER_EMAIL")
    pwd = os.getenv("SENDER_PASSWORD")
    
    if not sender or not pwd:
        console.print("[bold red]Email credentials missing in environment![/bold red]")
        return False, None

    msg = MIMEMultipart()
    msg['Subject'] = f"AlphaPulse | India Market Briefing - {datetime.now().strftime('%d %b')}"
    msg['From'] = f"AlphaPulse Intel <{sender}>"
    msg['To'] = ", ".join(receiver_list)

    full_html = f"""
    <!DOCTYPE html>
    <html>
    <body style="margin: 0; padding: 0; background-color: #ffffff; color: #1e293b;">
        <table align="center" border="0" cellpadding="0" cellspacing="0" width="100%" style="max-width: 650px; margin: auto; padding: 30px 15px;">
            <tr>
                <td style="padding-bottom: 25px; border-bottom: 2px solid #3b82f6;">
                    <h1 style="margin: 0; font-size: 1.6rem; color: #0f172a; font-weight: 800; letter-spacing: -0.02em;">
                        AlphaPulse <span style="color: #3b82f6;">Finance</span>
                    </h1>
                    <p style="margin: 5px 0 0 0; color: #64748b; font-size: 0.9rem;">
                        {datetime.now().strftime('%A, %d %B %Y')} | Macro & Markets
                    </p>
                </td>
            </tr>
            <tr>
                <td style="padding-top: 30px;">
                    {html_payload}
                </td>
            </tr>
            <tr>
                <td style="padding-top: 30px; border-top: 1px solid #e2e8f0; text-align: center;">
                    <p style="font-size: 0.75rem; color: #94a3b8; line-height: 1.5;">
                        This briefing is AI-aggregated from Business Standard, Financial Express, and RBI updates.<br>
                        For informational purposes only. Not financial advice.
                    </p>
                </td>
            </tr>
        </table>
    </body>
    </html>
    """
    
    msg.attach(MIMEText(full_html, 'html'))

    try:
        with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
            server.login(sender, pwd)
            server.send_message(msg)
        return True, full_html
    except Exception as e:
        console.print(f"[bold red]SMTP Error:[/bold red] {e}")
        return False, None