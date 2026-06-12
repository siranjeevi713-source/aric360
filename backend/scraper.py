"""
ARIC 360 – Web Scraper for RBI, SEBI, IRDAI Circulars
Fetches latest circulars and saves new ones to the database.
"""
import os
import re
import requests
from datetime import datetime
from bs4 import BeautifulSoup

# ── Source Configurations ─────────────────────────────────────────────────────
SOURCES = {
    "RBI": {
        "url": "https://www.rbi.org.in/Scripts/BS_CircularIndexDisplay.aspx",
        "base_url": "https://www.rbi.org.in",
        "selectors": {
            "rows": "table.tablebg tr",
            "title": "td:nth-child(2) a",
            "link": "td:nth-child(2) a",
            "date": "td:nth-child(1)",
        }
    },
    "SEBI": {
        "url": "https://www.sebi.gov.in/sebiweb/home/HomeAction.do?doListing=yes&sid=1&ssid=3&smid=0&act=0",
        "base_url": "https://www.sebi.gov.in",
        "selectors": {
            "rows": "table.table tr",
            "title": "td:nth-child(2) a",
            "link": "td:nth-child(2) a",
            "date": "td:nth-child(1)",
        }
    },
    "IRDAI": {
        "url": "https://www.irdai.gov.in/ADMINCMS/cms/NormalData_Layout.aspx?page=PageNo119&mid=5.2",
        "base_url": "https://www.irdai.gov.in",
        "selectors": {
            "rows": "table tr",
            "title": "td:nth-child(2) a",
            "link": "td:nth-child(2) a",
            "date": "td:nth-child(1)",
        }
    },
}

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "en-US,en;q=0.5",
}


def fetch_rbi_circulars(limit: int = 10) -> list[dict]:
    """Scrape latest RBI circulars."""
    try:
        resp = requests.get(SOURCES["RBI"]["url"], headers=HEADERS, timeout=15)
        resp.raise_for_status()
        soup = BeautifulSoup(resp.content, "html.parser")
        
        circulars = []
        rows = soup.select("table.tablebg tr")
        for row in rows[1:limit+1]:  # Skip header
            cells = row.find_all("td")
            if len(cells) < 2:
                continue
            
            link_tag = cells[1].find("a")
            if not link_tag:
                continue
            
            title = link_tag.get_text(strip=True)
            href = link_tag.get("href", "")
            url = href if href.startswith("http") else SOURCES["RBI"]["base_url"] + href
            
            date_text = cells[0].get_text(strip=True)
            try:
                pub_date = datetime.strptime(date_text, "%b %d, %Y")
            except ValueError:
                pub_date = datetime.utcnow()
            
            # Extract circular ID from URL or title
            circ_id_match = re.search(r"(RBI[/\w.-]+\d{4}[/\w.-]*)", title + url)
            circ_id = circ_id_match.group(1) if circ_id_match else f"RBI/{pub_date.year}/{len(circulars)+1}"
            
            circulars.append({
                "circular_id_str": circ_id,
                "title": title,
                "source": "RBI",
                "url": url,
                "published_date": pub_date,
                "status": "Pending"
            })
        
        return circulars
    except Exception as e:
        print(f"[SCRAPER] RBI fetch error: {e}")
        return []


def fetch_sebi_circulars(limit: int = 10) -> list[dict]:
    """Scrape latest SEBI circulars."""
    try:
        resp = requests.get(SOURCES["SEBI"]["url"], headers=HEADERS, timeout=15)
        resp.raise_for_status()
        soup = BeautifulSoup(resp.content, "html.parser")
        
        circulars = []
        rows = soup.select("table.table tr")
        for row in rows[1:limit+1]:
            cells = row.find_all("td")
            if len(cells) < 2:
                continue
            
            link_tag = cells[1].find("a") if len(cells) > 1 else None
            if not link_tag:
                continue
            
            title = link_tag.get_text(strip=True)
            href = link_tag.get("href", "")
            url = href if href.startswith("http") else SOURCES["SEBI"]["base_url"] + href
            
            date_text = cells[0].get_text(strip=True)
            try:
                pub_date = datetime.strptime(date_text, "%b %d, %Y")
            except ValueError:
                pub_date = datetime.utcnow()
            
            circulars.append({
                "circular_id_str": f"SEBI/{pub_date.year}/{len(circulars)+1:03d}",
                "title": title,
                "source": "SEBI",
                "url": url,
                "published_date": pub_date,
                "status": "Pending"
            })
        
        return circulars
    except Exception as e:
        print(f"[SCRAPER] SEBI fetch error: {e}")
        return []


def fetch_irdai_circulars(limit: int = 10) -> list[dict]:
    """Scrape latest IRDAI circulars."""
    try:
        resp = requests.get(SOURCES["IRDAI"]["url"], headers=HEADERS, timeout=15)
        resp.raise_for_status()
        soup = BeautifulSoup(resp.content, "html.parser")
        
        circulars = []
        for link_tag in soup.select("a[href*='.pdf']")[:limit]:
            title = link_tag.get_text(strip=True)
            href = link_tag.get("href", "")
            if not title or len(title) < 5:
                continue
            url = href if href.startswith("http") else SOURCES["IRDAI"]["base_url"] + href
            
            circulars.append({
                "circular_id_str": f"IRDAI/{datetime.now().year}/{len(circulars)+1:03d}",
                "title": title,
                "source": "IRDAI",
                "url": url,
                "published_date": datetime.utcnow(),
                "status": "Pending"
            })
        
        return circulars
    except Exception as e:
        print(f"[SCRAPER] IRDAI fetch error: {e}")
        return []


def scrape_all_sources(db_session=None) -> dict:
    """
    Fetch circulars from all three sources and save new ones to DB.
    Returns summary of new circulars found.
    """
    all_new = {"RBI": 0, "SEBI": 0, "IRDAI": 0, "total": 0}
    
    fetchers = {
        "RBI": fetch_rbi_circulars,
        "SEBI": fetch_sebi_circulars,
        "IRDAI": fetch_irdai_circulars,
    }
    
    for source, fetcher in fetchers.items():
        print(f"[SCRAPER] Checking {source}…")
        circulars = fetcher(limit=10)
        
        if db_session and circulars:
            import models
            for c_data in circulars:
                # Check if already exists
                existing = db_session.query(models.Circular).filter(
                    models.Circular.circular_id_str == c_data["circular_id_str"]
                ).first()
                
                if not existing:
                    new_circ = models.Circular(**c_data)
                    db_session.add(new_circ)
                    all_new[source] += 1
                    all_new["total"] += 1
                    
                    # Log it
                    db_session.add(models.AuditLog(
                        user_email="scheduler",
                        action="CIRCULAR_DETECTED",
                        details=f"New {source} circular: {c_data['title'][:80]}"
                    ))
            
            db_session.commit()
        
        print(f"[SCRAPER] {source}: {all_new[source]} new circulars found")
    
    return all_new
