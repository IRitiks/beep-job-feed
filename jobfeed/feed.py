
"""Tiny job feed for freshers."""
import json
import re
from urllib.parse import urlsplit, parse_qsl, urlencode, urlunsplit

CITY_ALIASES = {
    "bangalore": "Bengaluru",
    "gurgaon": "Gurugram",
    "delhi": "New Delhi",
    "navi mumbai": "Mumbai"
}


def load(path="data/jobs.json"):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def normalize_city(city):
    if city is None:
        return None

    city = " ".join(str(city).strip().split())

    if not city:
        return ""

    return CITY_ALIASES.get(city.casefold(), city.title())


def min_years(experience):
    if experience is None:
        return None

    experience = str(experience).lower()

    if "fresher" in experience or "intern" in experience:
        return 0

    numbers = re.findall(r"\d+(?:\.\d+)?", experience)

    return min(map(float, numbers)) if numbers else None


def is_fresher(job):
    years = min_years(job.get("experience"))

    return years is not None and years <= 1


def _clean_text(value):
    return " ".join(str(value or "").split()).casefold()


def _canonical_url(url):
    if not url:
        return ""

    parts = urlsplit(str(url).strip())

    tracking_names = {"fbclid", "gclid", "dclid", "ref", "source"}

    query = [
        (key, value)
        for key, value in parse_qsl(parts.query)
        if not key.lower().startswith("utm_")
        and key.lower() not in tracking_names
    ]

    return urlunsplit((
        parts.scheme.lower(),
        parts.netloc.lower(),
        parts.path.rstrip("/"),
        urlencode(query),
        ""
    ))


def dedupe(jobs):
    seen = set()
    output = []

    for job in jobs:
        key = (
            _clean_text(job.get("company")),
            _clean_text(job.get("title")),
            _clean_text(normalize_city(job.get("city")))
        )

        if not all(key):
            key += (_canonical_url(job.get("url")),)

        if key not in seen:
            seen.add(key)
            output.append(job)

    return output


def fresher_feed(jobs):
    return [
        dict(job, city=normalize_city(job.get("city")))
        for job in dedupe(jobs)
        if is_fresher(job)
    ]


def search(jobs, city=None, role_contains=None, fresher_only=True):

    if fresher_only:
        results = fresher_feed(jobs)
    else:
        results = [
            dict(job, city=normalize_city(job.get("city")))
            for job in dedupe(jobs)
        ]

    if city:
        city = _clean_text(normalize_city(city))

        results = [
            job for job in results
            if _clean_text(job.get("city")) == city
        ]

    if role_contains:
        role = _clean_text(role_contains)

        results = [
            job for job in results
            if role in _clean_text(job.get("title"))
        ]

    return sorted(
        results,
        key=lambda job: str(job.get("posted_on") or ""),
        reverse=True
    )
