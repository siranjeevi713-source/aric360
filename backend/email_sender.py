"""
ARIC 360 – Email Sender (SMTP / Gmail)
Sends notifications to department heads when new MAPs are assigned.
"""
import os
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.application import MIMEApplication
from datetime import datetime
from dotenv import load_dotenv

load_dotenv()

SMTP_SERVER = os.getenv("SMTP_SERVER", "smtp.gmail.com")
SMTP_PORT = int(os.getenv("SMTP_PORT", "587"))
SMTP_USER = os.getenv("SMTP_USER", "")
SMTP_PASSWORD = os.getenv("SMTP_PASSWORD", "")


def _get_connection():
    """Create and return an authenticated SMTP connection."""
    server = smtplib.SMTP(SMTP_SERVER, SMTP_PORT)
    server.ehlo()
    server.starttls()
    server.login(SMTP_USER, SMTP_PASSWORD)
    return server


def send_map_notification(
    dept_email: str,
    dept_name: str,
    map_id: str,
    map_title: str,
    deadline_days: int,
    risk_score: str,
    evidence_required: str,
    circular_title: str = "",
    attachment_path: str = None
) -> bool:
    """
    Send email to department when a new MAP is assigned to them.
    Returns True if sent successfully.
    """
    if not SMTP_USER or not SMTP_PASSWORD:
        print(f"[EMAIL] SMTP not configured – would have sent MAP notification to {dept_email}")
        return False
    
    subject = f"🚨 New Compliance Action Required – {map_id}: {map_title[:50]}"
    
    risk_color = {
        "Critical": "#ef4444",
        "High": "#f97316",
        "Medium": "#eab308",
        "Low": "#22c55e"
    }.get(risk_score, "#64748b")
    
    html_body = f"""
    <html>
    <body style="font-family:Arial,sans-serif;background:#0f172a;color:#e2e8f0;padding:20px;">
        <div style="max-width:600px;margin:0 auto;background:#1e293b;border-radius:12px;padding:28px;border:1px solid #334155;">
            <div style="display:flex;align-items:center;margin-bottom:20px;">
                <div style="background:#3b82f6;width:40px;height:40px;border-radius:10px;display:inline-flex;align-items:center;justify-content:center;margin-right:12px;">
                    <span style="color:white;font-weight:bold;font-size:1.1rem;">A</span>
                </div>
                <div>
                    <div style="font-size:1.2rem;font-weight:800;color:white;">ARIC 360</div>
                    <div style="font-size:0.8rem;color:#64748b;">Compliance Intelligence Platform</div>
                </div>
            </div>
            
            <div style="background:#0f172a;border-radius:8px;padding:16px;margin-bottom:20px;border-left:4px solid {risk_color};">
                <div style="font-size:0.75rem;color:{risk_color};font-weight:700;margin-bottom:6px;">{risk_score.upper()} PRIORITY ACTION REQUIRED</div>
                <div style="font-size:1.1rem;font-weight:700;color:white;">{map_title}</div>
                <div style="font-size:0.8rem;color:#64748b;margin-top:4px;">{map_id}</div>
            </div>
            
            <table style="width:100%;border-collapse:collapse;margin-bottom:20px;">
                <tr>
                    <td style="padding:8px;background:#0f172a;border-radius:6px 0 0 6px;font-size:0.8rem;color:#64748b;width:140px;">Department</td>
                    <td style="padding:8px;background:#1a2332;font-size:0.85rem;color:white;">{dept_name}</td>
                </tr>
                <tr>
                    <td style="padding:8px;background:#0f172a;font-size:0.8rem;color:#64748b;">Deadline</td>
                    <td style="padding:8px;background:#1a2332;font-size:0.85rem;color:#ef4444;font-weight:600;">{deadline_days} days from today</td>
                </tr>
                <tr>
                    <td style="padding:8px;background:#0f172a;font-size:0.8rem;color:#64748b;">Source Circular</td>
                    <td style="padding:8px;background:#1a2332;font-size:0.85rem;color:#94a3b8;">{circular_title}</td>
                </tr>
                <tr>
                    <td style="padding:8px;background:#0f172a;border-radius:0 0 0 6px;font-size:0.8rem;color:#64748b;">Evidence Required</td>
                    <td style="padding:8px;background:#1a2332;border-radius:0 0 6px 0;font-size:0.85rem;color:#60a5fa;">{evidence_required}</td>
                </tr>
            </table>
            
            <div style="text-align:center;margin:20px 0;">
                <a href="http://localhost:8000/my-tasks.html" 
                   style="background:linear-gradient(135deg,#3b82f6,#6366f1);color:white;padding:12px 28px;border-radius:8px;text-decoration:none;font-weight:600;font-size:0.9rem;display:inline-block;">
                    View & Upload Evidence in ARIC 360 →
                </a>
            </div>
            
            <div style="font-size:0.75rem;color:#475569;text-align:center;padding-top:16px;border-top:1px solid #334155;">
                This is an automated notification from ARIC 360 Compliance Platform.<br>
                Generated at {datetime.now().strftime("%d %b %Y %I:%M %p")}
            </div>
        </div>
    </body>
    </html>
    """
    
    msg = MIMEMultipart("alternative")
    msg["Subject"] = subject
    msg["From"] = f"ARIC 360 <{SMTP_USER}>"
    msg["To"] = dept_email
    msg.attach(MIMEText(html_body, "html"))
    
    if attachment_path and os.path.exists(attachment_path):
        try:
            with open(attachment_path, "rb") as f:
                part = MIMEApplication(f.read(), Name=os.path.basename(attachment_path))
            part['Content-Disposition'] = f'attachment; filename="{os.path.basename(attachment_path)}"'
            msg.attach(part)
        except Exception as e:
            print(f"[EMAIL] ❌ Failed to attach file {attachment_path}: {e}")
    
    try:
        server = _get_connection()
        server.sendmail(SMTP_USER, [dept_email], msg.as_string())
        server.quit()
        print(f"[EMAIL] [OK] MAP notification sent to {dept_email}")
        return True
    except Exception as e:
        print(f"[EMAIL] [FAIL] Failed to send to {dept_email}: {e}")
        return False


def send_overdue_reminder(
    dept_email: str,
    dept_name: str,
    overdue_maps: list[dict]
) -> bool:
    """Send daily overdue reminder email listing all overdue MAPs."""
    if not SMTP_USER or not SMTP_PASSWORD:
        print(f"[EMAIL] SMTP not configured – would send overdue reminder to {dept_email}")
        return False
    
    subject = f"⚠ ARIC 360 – {len(overdue_maps)} Overdue Compliance MAPs for {dept_name}"
    
    maps_html = ""
    for m in overdue_maps:
        maps_html += f"""
        <tr>
            <td style="padding:8px;color:#3b82f6;font-weight:600;">{m.get('map_id','')}</td>
            <td style="padding:8px;color:white;">{m.get('title','')}</td>
            <td style="padding:8px;color:#ef4444;">{m.get('days_overdue',0)} days</td>
        </tr>"""
    
    html_body = f"""
    <html>
    <body style="font-family:Arial,sans-serif;background:#0f172a;color:#e2e8f0;padding:20px;">
        <div style="max-width:600px;margin:0 auto;background:#1e293b;border-radius:12px;padding:28px;">
            <h2 style="color:#ef4444;">⚠ Overdue Compliance Actions – {dept_name}</h2>
            <p style="color:#94a3b8;">The following MAPs are overdue and require immediate attention:</p>
            <table style="width:100%;border-collapse:collapse;">
                <thead><tr>
                    <th style="text-align:left;padding:8px;color:#64748b;border-bottom:1px solid #334155;">MAP ID</th>
                    <th style="text-align:left;padding:8px;color:#64748b;border-bottom:1px solid #334155;">Title</th>
                    <th style="text-align:left;padding:8px;color:#64748b;border-bottom:1px solid #334155;">Overdue By</th>
                </tr></thead>
                <tbody>{maps_html}</tbody>
            </table>
            <p style="color:#ef4444;margin-top:16px;">⚠ Non-compliance may result in regulatory penalties. Please upload evidence immediately.</p>
        </div>
    </body>
    </html>
    """
    
    msg = MIMEMultipart("alternative")
    msg["Subject"] = subject
    msg["From"] = f"ARIC 360 <{SMTP_USER}>"
    msg["To"] = dept_email
    msg.attach(MIMEText(html_body, "html"))
    
    try:
        server = _get_connection()
        server.sendmail(SMTP_USER, [dept_email], msg.as_string())
        server.quit()
        print(f"[EMAIL] ✅ Overdue reminder sent to {dept_email}")
        return True
    except Exception as e:
        print(f"[EMAIL] ❌ Failed to send overdue reminder to {dept_email}: {e}")
        return False


def test_smtp_connection(smtp_user: str, smtp_password: str) -> bool:
    """Test SMTP connection – used from Settings page."""
    global SMTP_USER, SMTP_PASSWORD
    _prev_user, _prev_pass = SMTP_USER, SMTP_PASSWORD
    SMTP_USER = smtp_user
    SMTP_PASSWORD = smtp_password
    try:
        server = _get_connection()
        server.quit()
        SMTP_USER, SMTP_PASSWORD = _prev_user, _prev_pass
        return True
    except Exception:
        SMTP_USER, SMTP_PASSWORD = _prev_user, _prev_pass
        return False
