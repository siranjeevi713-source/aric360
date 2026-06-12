"""
Full end-to-end test: SMTP connection -> Send test email -> Upload file -> AI process -> Email notification
"""
import os, sys
sys.path.append(os.path.dirname(__file__))
sys.stdout.reconfigure(encoding='utf-8')

from dotenv import load_dotenv
load_dotenv()

# Step 1: Test SMTP Connection
print("=" * 60)
print("STEP 1: Testing SMTP Connection...")
print("=" * 60)

from email_sender import _get_connection, SMTP_USER, SMTP_PASSWORD
print(f"  SMTP_USER: {SMTP_USER}")
print(f"  SMTP_PASSWORD: {'*' * (len(SMTP_PASSWORD) - 4) + SMTP_PASSWORD[-4:] if SMTP_PASSWORD else 'NOT SET'}")

try:
    server = _get_connection()
    server.quit()
    print("  [OK] SMTP Connection SUCCESS! Gmail is connected.\n")
except Exception as e:
    print(f"  [FAIL] SMTP Connection FAILED: {e}\n")
    sys.exit(1)

# Step 2: Send a direct test email
print("=" * 60)
print("STEP 2: Sending test email to receiver...")
print("=" * 60)

from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from datetime import datetime

receiver = os.getenv("DEPT_EMAIL_COMPLIANCE", "siranannamalai@gmail.com")
print(f"  Receiver: {receiver}")

msg = MIMEMultipart("alternative")
msg["Subject"] = f"ARIC 360 - Email Test ({datetime.now().strftime('%H:%M:%S')})"
msg["From"] = f"ARIC 360 <{SMTP_USER}>"
msg["To"] = receiver

html = f"""
<html>
<body style="font-family:Arial,sans-serif;background:#0f172a;color:#e2e8f0;padding:20px;">
    <div style="max-width:600px;margin:0 auto;background:#1e293b;border-radius:12px;padding:28px;border:1px solid #334155;">
        <h2 style="color:#3b82f6;">ARIC 360 - Email Test Successful!</h2>
        <p style="color:#94a3b8;">This is a test email from your ARIC 360 Compliance Platform.</p>
        <div style="background:rgba(34,197,94,0.1);border:1px solid rgba(34,197,94,0.3);border-radius:8px;padding:16px;margin:16px 0;">
            <div style="color:#22c55e;font-weight:700;font-size:1.1rem;">Email System is Working!</div>
            <div style="color:#94a3b8;margin-top:8px;">
                Sent at: {datetime.now().strftime("%d %b %Y %I:%M:%S %p")}<br>
                From: {SMTP_USER}<br>
                To: {receiver}
            </div>
        </div>
        <p style="color:#64748b;font-size:0.85rem;">When you upload a circular, the AI will process it and send real MAP notifications to this email.</p>
    </div>
</body>
</html>
"""
msg.attach(MIMEText(html, "html"))

try:
    server = _get_connection()
    server.sendmail(SMTP_USER, [receiver], msg.as_string())
    server.quit()
    print(f"  [OK] Test email SENT to {receiver}!")
    print(f"  Check your inbox now!\n")
except Exception as e:
    print(f"  [FAIL] Failed to send: {e}\n")
    sys.exit(1)

# Step 3: Full Upload + AI + Email flow
print("=" * 60)
print("STEP 3: Running full Upload -> AI -> MAP -> Email flow...")
print("=" * 60)

sample_circular = """
RBI CIRCULAR NO: DBR/2026-27/99
DATE: 10 June 2026
SUBJECT: Mandatory Implementation of Enhanced Customer Due Diligence for High-Value Transactions

All Scheduled Commercial Banks are hereby directed to implement the following:

1. ENHANCED KYC VERIFICATION: All customers with transactions exceeding Rs. 10 lakhs per month must undergo enhanced KYC verification within 60 days.

2. AML TRANSACTION MONITORING: Banks must upgrade their AML transaction monitoring systems to detect suspicious patterns in cross-border remittances within 45 days.

3. STAFF TRAINING: All front-office staff must complete mandatory AML/CFT training program within 30 days.

Non-compliance will attract penalties under Section 47A of the Banking Regulation Act, 1949.
"""

from ai_processor import extract_maps_from_text
print("  Sending circular text to Gemini 2.5 Flash...")
maps = extract_maps_from_text(sample_circular)
print(f"  [OK] AI extracted {len(maps)} MAPs!\n")

for i, m in enumerate(maps, 1):
    print(f"  MAP-{i:03d}: {m.get('title', 'N/A')}")
    print(f"    Department: {m.get('department', 'N/A')}")
    print(f"    Risk: {m.get('risk_score', 'N/A')}")
    print(f"    Deadline: {m.get('deadline_days', 'N/A')} days")
    print()

# Step 4: Send real MAP notification emails
print("=" * 60)
print("STEP 4: Sending MAP notification emails...")
print("=" * 60)

from email_sender import send_map_notification

for i, m in enumerate(maps, 1):
    map_id = f"MAP-{i:03d}"
    dept = m.get("department", "Compliance")
    
    dept_key = f"DEPT_EMAIL_{dept.upper()}"
    dept_email = os.getenv(dept_key, receiver)
    
    print(f"  Sending {map_id} notification to {dept} ({dept_email})...")
    
    # Create a dummy attachment to test the attachment feature
    import tempfile
    temp_fd, temp_path = tempfile.mkstemp(suffix=".txt", prefix="Test_Circular_")
    with os.fdopen(temp_fd, 'w') as f:
        f.write(sample_circular)
    
    success = send_map_notification(
        dept_email=dept_email,
        dept_name=dept,
        map_id=map_id,
        map_title=m.get("title", "Untitled"),
        deadline_days=m.get("deadline_days", 90),
        risk_score=m.get("risk_score", "Medium"),
        evidence_required=m.get("evidence_required", "Required documents"),
        circular_title="DBR/2026-27/99 - Enhanced Customer Due Diligence",
        attachment_path=temp_path
    )
    
    if success:
        print(f"  [OK] {map_id} email SENT!")
    else:
        print(f"  [FAIL] {map_id} email FAILED!")

print()
print("=" * 60)
print("FULL TEST COMPLETE!")
print(f"Check {receiver} inbox for all emails!")
print("=" * 60)
