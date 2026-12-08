from urllib.parse import urlparse, urlunparse
import json, re

CITY_ALIASES = {
    "bangalore": "Bengaluru",
    "gurgaon": "Gurugram",
    "delhi": "New Delhi",
    "navi mumbai": "Mumbai",
}

def load(path="data/jobs.json"):
    with open(path) as f:
        return json.load(f)

def normalize_city(city):
    c = city.strip().lower()
    if c in CITY_ALIASES:
        return CITY_ALIASES[c]
    return " ".join(w.capitalize() for w in c.split())

def min_years(experience):
    """Smallest number of years a post accepts. 'Fresher'/'Internship' = 0."""
    e = experience.lower()
    if "fresher" in e or "intern" in e:
        return 0
    nums = re.findall(r"\d+", e)
    return min(int(n) for n in nums) if nums else None

def is_fresher(job):
    """A post is for freshers if it accepts 0 or 1 years."""
    y = min_years(job["experience"])
    return y is not None and y <= 1

def _clean_url(url):
    if not url:
        return ""
    parsed = urlparse(url.strip())
    path = parsed.path.rstrip("/").lower()
    return urlunparse((parsed.scheme.lower(), parsed.netloc.lower(), path, "", "", ""))

def dedupe(jobs):
    """Remove the same post listed twice (same company + title + city)."""
    seen, out = set(), []
    for j in jobs:
        comp = j.get("company", "").strip().lower()
        title = j.get("title", "").strip().lower()
        city = normalize_city(j.get("city", "")).lower()
        url_key = _clean_url(j.get("url", ""))
        k = (comp, title, city, url_key) if url_key else (comp, title, city)
        if k not in seen:
            seen.add(k)
            out.append(j)
    return out

def fresher_feed(jobs):
    return [dict(j, city=normalize_city(j["city"])
    ) for j in dedupe(jobs) if is_fresher(j)]

def search(jobs, city=None, role_contains=None, fresher_only=True):
    items = fresher_feed(jobs) if fresher_only else [
        dict(j, city=normalize_city(j["city"])) for j in dedupe(jobs)
    ]
    if city and city.strip():
        target_city = normalize_city(city).lower()
        items = [j for j in items if j.get("city", "").lower() == target_city]
    if role_contains and role_contains.strip():
        q = role_contains.strip().lower()
        items = [j for j in items if q in j.get("title", "").lower()]
    return sorted(items, key=lambda j: j.get("posted_on", ""), reverse=True)