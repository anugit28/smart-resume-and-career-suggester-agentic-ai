from __future__ import annotations
import requests
import json
import time
import argparse
from urllib.parse import urljoin, urlparse
from bs4 import BeautifulSoup
import urllib.robotparser
from typing import List, Dict, Optional


DEFAULT_HEADERS = {
"User-Agent": "JobScraperBot/1.0 (+https://example.com)"
}

def can_fetch_url(url: str, user_agent: str = DEFAULT_HEADERS["User-Agent"]) -> bool:
    parsed = urlparse(url)
    robots_url = f"{parsed.scheme}://{parsed.netloc}/robots.txt"
    rp = urllib.robotparser.RobotFileParser()
    try:
        rp.set_url(robots_url)
        rp.read()
        return rp.can_fetch(user_agent, url)
    except Exception:
        return True
# If robots.txt cannot be fetched, be conservative: return False would block too much.
# We'll return True but you should manually verify robots.txt for production.


def fetch_page(url: str, timeout: int = 10) -> Optional[str]:
    if not can_fetch_url(url):
        print(f"robots.txt prevents scraping {url} — skipping")
        return None
    try:
        r = requests.get(url, headers=DEFAULT_HEADERS, timeout=timeout)
        r.raise_for_status()
        time.sleep(1) # polite delay
        return r.text
    except Exception as e:
        print(f"failed to fetch {url}: {e}")
        return None
    
def extract_jsonld_jobs(html: str) -> List[Dict]:
    soup = BeautifulSoup(html, "lxml")
    scripts = soup.find_all("script", type="application/ld+json")
    jobs = []
    for s in scripts:
        try:
            raw = json.loads(s.string)
        except Exception:
            continue
        candidates = raw if isinstance(raw, list) else [raw]
        for c in candidates:
            if isinstance(c, dict) and c.get("@graph"):
                for node in c["@graph"]:
                    if node.get("@type") and "JobPosting" in str(node.get("@type")):
                        jobs.append(node)
            elif isinstance(c, dict) and c.get("@type") and "JobPosting" in str(c.get("@type")):
                jobs.append(c)
    return jobs




def fallback_css_extract(html: str, selectors: Dict[str, str]) -> Dict:
    soup = BeautifulSoup(html, "lxml")
    out = {}
    for k, sel in selectors.items():
        el = soup.select_one(sel)
        out[k] = el.get_text(strip=True) if el else ""
        return out



def fetch_and_extract(url: str, selectors: Optional[Dict[str, str]] = None) -> List[Dict]:
    html = fetch_page(url)
    if not html:
        return []
    jobs = extract_jsonld_jobs(html)
    if jobs:
        return jobs
    if selectors:
        f = fallback_css_extract(html, selectors)
        job = {
            "title": f.get("title", ""),
            "hiringOrganization": {"name": f.get("company", "")},
            "description": f.get("desc", ""),
            "jobLocation": {"address": {"addressLocality": f.get("location", "")}},
            "url": url
            }
        return [job]
    return []





if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--url", help="single job posting URL to scrape")
    parser.add_argument("--out", default="jobs_raw.json", help="output filename")
    args = parser.parse_args()


if not args.url:
    print("Please pass --url <job_url>")
    raise SystemExit(1)

  
jobs = fetch_and_extract(args.url)
with open(args.out, "w", encoding="utf-8") as f:
    json.dump(jobs, f, ensure_ascii=False, indent=2)
print(f"wrote {len(jobs)} job nodes to {args.out}")