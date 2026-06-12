"""
ARIC 360 – Celery Background Scheduler
Runs hourly to scrape new circulars and send overdue reminders.
"""
import os
from celery import Celery
from celery.schedules import crontab
from dotenv import load_dotenv

load_dotenv()

REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379/0")

app = Celery("aric360", broker=REDIS_URL, backend=REDIS_URL)

app.conf.beat_schedule = {
    # Scrape all regulatory portals every hour
    "scrape-regulators-hourly": {
        "task": "scheduler.scrape_and_process",
        "schedule": crontab(minute=0, hour="*"),
    },
    # Send overdue reminders every morning at 9 AM
    "send-overdue-reminders-daily": {
        "task": "scheduler.send_overdue_reminders",
        "schedule": crontab(minute=0, hour=9),
    },
    # Auto-mark MAPs as Overdue every day at midnight
    "mark-overdue-maps": {
        "task": "scheduler.mark_overdue_maps",
        "schedule": crontab(minute=0, hour=0),
    },
}

app.conf.timezone = "Asia/Kolkata"


@app.task(bind=True, max_retries=3)
def scrape_and_process(self):
    """
    Celery task: Scrape RBI/SEBI/IRDAI for new circulars.
    For each new circular, trigger AI MAP generation and email notifications.
    """
    try:
        from database import SessionLocal
        from scraper import scrape_all_sources
        from ai_processor import extract_maps_from_text
        from email_sender import send_map_notification
        import models

        db = SessionLocal()
        
        print("[TASK] Starting regulatory scrape…")
        results = scrape_all_sources(db_session=db)
        print(f"[TASK] Scrape complete: {results}")
        
        # Process any 'Pending' circulars that have a URL (auto-scraped ones)
        pending = db.query(models.Circular).filter(
            models.Circular.status == "Pending",
            models.Circular.url.isnot(None)
        ).limit(5).all()
        
        for circular in pending:
            print(f"[TASK] Processing: {circular.title}")
            circular.status = "Processing"
            db.commit()
            
            # For URL-based circulars, try to fetch and extract text
            if circular.url:
                try:
                    import requests
                    resp = requests.get(circular.url, timeout=15)
                    from pdf_processor import extract_text_from_pdf
                    # If it's a direct PDF link
                    if "pdf" in circular.url.lower() or "pdf" in resp.headers.get("content-type", ""):
                        import tempfile
                        with tempfile.NamedTemporaryFile(suffix=".pdf", delete=False) as tmp:
                            tmp.write(resp.content)
                            tmp_path = tmp.name
                        circular.text_content = extract_text_from_pdf(tmp_path)
                        os.unlink(tmp_path)
                    else:
                        # HTML page – extract text
                        from bs4 import BeautifulSoup
                        soup = BeautifulSoup(resp.content, "html.parser")
                        circular.text_content = soup.get_text(separator="\n", strip=True)[:10000]
                except Exception as e:
                    print(f"[TASK] Could not fetch text for {circular.title}: {e}")
            
            if circular.text_content:
                # Generate MAPs
                ai_maps = extract_maps_from_text(circular.text_content)
                existing_count = db.query(models.MAP).count()
                
                for i, m in enumerate(ai_maps):
                    map_id_str = f"MAP-{str(existing_count + i + 1).zfill(3)}"
                    dept = db.query(models.Department).filter(
                        models.Department.name == m.get("department", "Compliance")
                    ).first()
                    
                    new_map = models.MAP(
                        map_id_str=map_id_str,
                        circular_id=circular.id,
                        title=m.get("title", "Untitled"),
                        description=m.get("description", ""),
                        department_id=dept.id if dept else 1,
                        deadline_days=m.get("deadline_days", 90),
                        evidence_required=m.get("evidence_required", "Compliance document"),
                        risk_score=m.get("risk_score", "Medium"),
                        penalty_exposure=m.get("penalty_exposure", 0.0),
                        status="Pending"
                    )
                    db.add(new_map)
                    db.flush()
                    
                    # Send email notification
                    if dept:
                        send_map_notification(
                            dept_email=dept.email,
                            dept_name=dept.name,
                            map_id=map_id_str,
                            map_title=new_map.title,
                            deadline_days=new_map.deadline_days,
                            risk_score=new_map.risk_score,
                            evidence_required=new_map.evidence_required,
                            circular_title=circular.title
                        )
                
                circular.status = "Processed"
                circular.maps_count = len(ai_maps)
            else:
                circular.status = "Pending"  # Will retry next run
            
            db.commit()
        
        db.close()
        return {"status": "success", "new_circulars": results.get("total", 0)}
    
    except Exception as exc:
        print(f"[TASK] scrape_and_process error: {exc}")
        raise self.retry(exc=exc, countdown=300)


@app.task
def send_overdue_reminders():
    """Send daily overdue reminder emails to each department."""
    from database import SessionLocal
    from email_sender import send_overdue_reminders as send_reminders
    import models
    from datetime import datetime
    
    db = SessionLocal()
    
    departments = db.query(models.Department).all()
    for dept in departments:
        overdue_maps = db.query(models.MAP).filter(
            models.MAP.department_id == dept.id,
            models.MAP.status == "Overdue"
        ).all()
        
        if overdue_maps:
            maps_list = [
                {"map_id": m.map_id_str, "title": m.title, "days_overdue": 0}
                for m in overdue_maps
            ]
            send_reminders(dept.email, dept.name, maps_list)
    
    db.close()
    return {"status": "sent"}


@app.task
def mark_overdue_maps():
    """Mark any MAPs whose deadline has passed as Overdue."""
    from database import SessionLocal
    import models
    from datetime import datetime
    
    db = SessionLocal()
    updated = 0
    
    pending_maps = db.query(models.MAP).filter(
        models.MAP.status.in_(["Pending", "In Progress"]),
        models.MAP.deadline_date.isnot(None)
    ).all()
    
    now = datetime.utcnow()
    for m in pending_maps:
        if m.deadline_date and m.deadline_date < now:
            m.status = "Overdue"
            updated += 1
    
    db.commit()
    db.close()
    
    print(f"[TASK] Marked {updated} MAPs as Overdue")
    return {"maps_marked_overdue": updated}
