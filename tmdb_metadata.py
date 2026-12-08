#!/usr/bin/env python3
"""
Create a TMDB metadata CSV from a Letterboxd export (diary.csv or ratings.csv: Name, Year, ...).
The Letterboxd file is left untouched. Films logged more than once (rewatches) are looked
up only once. Each metadata row carries letterboxd_name and letterboxd_year, so the two
files can be joined on Name + Year.

Posters (500 px) are saved as poster_<n>.jpg next to the output CSV, where n is the film's
row number in that CSV. Films without a poster are skipped.

Auth: set TMDB_TOKEN (v4 read access token) or TMDB_API_KEY (v3 key).
Usage: python tmdb_metadata.py diary.csv -o tmdb_metadata.csv
"""
import argparse
import csv
import os
import sys
import time

import requests

BASE = "https://api.themoviedb.org/3"

session = requests.Session()
if os.environ.get("TMDB_TOKEN"):
    session.headers["Authorization"] = f"Bearer {os.environ['TMDB_TOKEN']}"
elif os.environ.get("TMDB_API_KEY"):
    session.params = {"api_key": os.environ["TMDB_API_KEY"]}
else:
    sys.exit("Set TMDB_TOKEN or TMDB_API_KEY first.")


def get(path, **params):
    for attempt in range(5):
        r = session.get(f"{BASE}{path}", params=params, timeout=15)
        if r.status_code == 429:
            time.sleep(int(r.headers.get("Retry-After", 2)))
            continue
        r.raise_for_status()
        return r.json()
    raise RuntimeError("rate limited too many times")


images = requests.Session()  # reuses connections to the image server


def download(url, path):
    """Download an image (3 tries). Returns True on success; writes the file only then."""
    for attempt in range(3):
        try:
            r = images.get(url, timeout=15)
            r.raise_for_status()
            with open(path, "wb") as f:
                f.write(r.content)
            return True
        except requests.RequestException:
            time.sleep(2)
    return False


def lookup(name, year):
    params = {"query": name}
    if year:
        params["primary_release_year"] = year
    results = get("/search/movie", **params)["results"]
    if not results and year:
        # TMDB and Letterboxd sometimes differ by a year (e.g. premiere vs. general release)
        for r in get("/search/movie", query=name)["results"]:
            ry = (r.get("release_date") or "")[:4]
            if ry.isdigit() and abs(int(ry) - int(year)) <= 1:
                results = [r]
                break
    if not results:
        return None
    d = get(f"/movie/{results[0]['id']}", append_to_response="credits,external_ids")
    crew, cast = d["credits"]["crew"], d["credits"]["cast"]
    return {
        "tmdb_id": d["id"],
        "imdb_id": d["external_ids"].get("imdb_id"),
        "title": d["title"],
        "original_title": d["original_title"],
        "release_date": d.get("release_date"),
        "runtime": d.get("runtime"),
        "genres": "; ".join(g["name"] for g in d["genres"]),
        "tagline": d.get("tagline"),
        "overview": d.get("overview"),
        "original_language": d.get("original_language"),
        "countries": "; ".join(c["name"] for c in d["production_countries"]),
        "directors": "; ".join(c["name"] for c in crew if c["job"] == "Director"),
        "cast": "; ".join(c["name"] for c in cast[:10]),
        "vote_average": d.get("vote_average"),
        "vote_count": d.get("vote_count"),
        "poster_url": f"https://image.tmdb.org/t/p/original{d['poster_path']}" if d.get("poster_path") else None,
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("input")
    ap.add_argument("-o", "--output", default="tmdb_metadata.csv")
    args = ap.parse_args()
    folder = os.path.dirname(args.output)  # posters go next to the metadata CSV

    with open(args.input, newline="", encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))

    # Diary entries repeat for rewatches: look up each film once
    seen, unique = set(), []
    for row in rows:
        key = (row["Name"], row.get("Year"))
        if key not in seen:
            seen.add(key)
            unique.append(row)
    print(f"{len(rows)} entries -> {len(unique)} unique films")
    rows = unique

    out, missing = [], 0
    for i, row in enumerate(rows, 1):
        name, year = row["Name"], row.get("Year")
        meta = lookup(name, year) or {}
        if meta.get("poster_url"):
            small = meta["poster_url"].replace("/original/", "/w500/")
            if not download(small, os.path.join(folder, f"poster_{meta['tmdb_id']}.jpg")):
                print(f"          poster download failed for {name}")
        if not meta:
            missing += 1
        print(f"[{i}/{len(rows)}] {'OK     ' if meta else 'MISSING'} {name} ({year})")
        out.append({
            "letterboxd_name": name,
            "letterboxd_year": year,
            **meta,
        })
        time.sleep(0.05)

    fields = list(dict.fromkeys(k for r in out for k in r))
    with open(args.output, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(out)
    print(f"\nDone. {len(rows) - missing} matched, {missing} not found -> {args.output}")


if __name__ == "__main__":
    main()
