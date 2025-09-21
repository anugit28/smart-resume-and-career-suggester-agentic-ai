import json
import re
from typing import Dict, List
import argparse

def load_skill_list(path: str = "skills_list.txt") -> List[str]:
    with open(path, "r", encoding="utf-8") as f:
        return [line.strip() for line in f if line.strip()]

def normalize_whitespace(text: str) -> str:
    return re.sub(r"\s+", " ", text.strip())

def extract_skills_by_list(text: str, skills: List[str]) -> List[str]:
    text_low = text.lower()
    found = set()
    for s in skills:
        s_low = s.lower()
        pattern = r"\b" + re.escape(s_low) + r"\b"
        if re.search(pattern, text_low):
            found.add(s)
    return sorted(list(found))

def standardize_job(raw_node: Dict, skills_list: List[str]) -> Dict:
    title = raw_node.get("title") or raw_node.get("name") or ""
    company = ""
    if raw_node.get("hiringOrganization"):
        ho = raw_node["hiringOrganization"]
        company = ho.get("name") if isinstance(ho, dict) else str(ho)
    
    description = raw_node.get("description") or raw_node.get("jobDescription") or ""

    location = ""
    jl = raw_node.get("jobLocation")
    if isinstance(jl, dict):
        addr = jl.get("address") or {}
        location = addr.get("addressLocality") or addr.get("addressRegion") or ""

    url = raw_node.get("url") or raw_node.get("@id") or ""
    posted_date = raw_node.get("datePosted") or raw_node.get("postedDate") or ""

    description = normalize_whitespace(description)

    # Skill extraction
    skills = raw_node.get("skills") or raw_node.get("skillsRequired") or []
    if isinstance(skills, str):
        skills = [s.strip() for s in re.split(r",|;|\\n", skills) if s.strip()]

    # Combine explicit skills with our matched skills
    matched = extract_skills_by_list(title + "\n" + description, skills_list)
    combined = sorted(list(set([s for s in skills if isinstance(s, str)] + matched)))

    out = {
        "title": title,
        "company": company,
        "description": description,
        "skills": combined,
        "location": location,
        "url": url,
        "posted_date": posted_date,
        "source": raw_node.get("source", "scraper"),
    }
    return out

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--raw", default="jobs_raw.json", help="raw jsonld output from scraper")
    parser.add_argument("--out", default="jobs_processed.json")
    parser.add_argument("--skills", default="skills_list.txt")
    args = parser.parse_args()

    skills = load_skill_list(args.skills)
    with open(args.raw, "r", encoding="utf-8") as f:
        raw = json.load(f)

    processed = [standardize_job(node, skills) for node in raw]
    with open(args.out, "w", encoding="utf-8") as f:
        json.dump(processed, f, ensure_ascii=False, indent=2)
    
    print(f"Wrote {len(processed)} processed jobs to {args.out}")