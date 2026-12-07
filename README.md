# Job feed (fresher jobs)

A small job feed for freshers: cleans `data/jobs.json`, keeps posts that accept 0 to 1 years of experience, and shows them newest first.
Pehla Kadam is a fictional company and all data is made up.

## Layout

    index.html, style.css, script.js   frontend (static, no build step)
    assets/logo.png                    header logo (optional; the page works without it)
    server.py                          GET /jobs endpoint (Python standard library only)
    jobfeed/feed.py                    cleaning + search() logic
    data/jobs.json                     the 325 posts
    tests/                             test_feed.py (given), test_search.py (mine)
    NOTES.md                           what broke, what changed, what I threw away

## Run the tests

    pip install pytest
    pytest -q                          # 8 tests, run from the repo root

## Backend

    python server.py                   # port 8000, or PORT=8001 python server.py
    curl "localhost:8000/jobs?city=Pune&q=analyst"

- `city`: matched after cleaning, so `bangalore` finds Bengaluru.
- `q`: case-insensitive match on the job title.
- `all=1`: include posts that are not for freshers.
- Returns JSON, newest first.

## Frontend

Needs http, so opening the file directly will not load the data:

    python -m http.server 8080         # then open http://localhost:8080/

- A city button beside the search bar opens a side panel listing every city with counts.
- The search box filters by job title.
- The page re-implements the same cleaning rules as `feed.py` in `script.js`.

Deploy by publishing the repo root on GitHub Pages, Netlify or Vercel. No build step.
Keep `index.html`, `style.css`, `script.js`, `data/` and `assets/` together, and mind the case of file names on GitHub Pages.