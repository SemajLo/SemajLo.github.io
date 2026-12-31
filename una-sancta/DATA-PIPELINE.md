# Una Sancta — Global Catholic Data Pipeline

## Why this pipeline exists
LocalMass is not a global parish database. Una Sancta must build a country-by-country source network from official episcopal conferences, dioceses/eparchies and parish websites.

## Initial official source seeds
- India — CBCI (includes the Latin, Syro-Malabar and Syro-Malankara hierarchies) and CCBI (Latin bishops).
- England and Wales — CBCEW diocesan directory.
- Canada — CCCB directory, including Eastern eparchies/exarchates.
- Southern Africa — SACBC directory.

These are starting points, not worldwide coverage. More national conferences and diocesan directories must be added country by country.

## Two trust levels
- `diocesan-review-queue.json`: crawler discoveries only. Never display these as parishes or liturgical events.
- `parishes.json`: curated, human-reviewed parish records. Only this dataset may create globe markers.

## Scraping policy
The crawler checks robots.txt, uses a descriptive user-agent, applies a per-host delay, restricts traversal to configured conference hosts and domains linked by those directories, and stores candidate URLs/titles rather than copying page content. It does not bypass logins, CAPTCHAs, access controls or rate limits. Check each site's terms and obtain permission where required. Stop crawling any site that disallows it.

## Required review before publishing a parish
1. Confirm the source is an official Catholic diocese/eparchy/parish or is linked by its episcopal conference.
2. Confirm the community is a Catholic Church sui iuris in full communion with Rome.
3. Verify parish name, address, coordinates, country, diocese/eparchy and Church sui iuris/rite.
4. Verify the published Mass/Divine Liturgy/Holy Qurbana and Adoration schedules against the parish's own current page.
5. Preserve source URL, checked-at timestamp, timezone, last-updated date and correction contact.
6. Label timetable data as SCHEDULE_REPORTED, never as confirmed live. Only a parish-authorised live signal can establish PARISH_CONFIRMED.

## Licensing
Do not scrape or reuse MassTimes.org's database without written permission; its published terms explicitly reserve the data. Catholic Geo's public jurisdictional layers are CC BY-NC-ND 4.0 with limited attributes; do not distribute adapted copies. Review each source's terms independently.

## Run locally
```bash
python -m pip install -r requirements.txt
python scripts/crawl_dioceses.py
```

The weekly GitHub Actions workflow refreshes the candidate review queue. It does not automatically publish unreviewed data.
