# MedTier architecture

Draft, December 2026.

MedTier is deliberately small: one web app, one API and one database. For a solo project with a four-week build, microservices or Kubernetes would only add things to break.

## Overview

```mermaid
flowchart LR
  subgraph Phone["Phone browser (PWA)"]
    UI["Next.js app<br/>Care, Places, Medicines, Learn"]
    GEO["Distance math<br/>(location never leaves the phone)"]
  end

  subgraph API["FastAPI on AWS Lambda"]
    R["Routers (thin)"]
    subgraph Domain["domain/ (pure, no I/O)"]
      SAFE["Red-flag rules"]
      CARE["Care-level rules"]
    end
    INTAKE["Intake step (LangGraph)<br/>extract + follow-up"]
    ADP["Adapters: LLM, DB, cache"]
  end

  DB[("PostgreSQL + PostGIS<br/>places, hours, facts, medicines")]
  REDIS[("Redis (Upstash)<br/>cache, rate limits")]
  LLM["OpenAI API, store=false<br/>(extraction only)"]
  JOBS["Nightly import<br/>(GitHub Actions)"]
  SRC["Public sources<br/>NPPES, OSM, Census geocoder,<br/>openFDA, RxNorm"]

  UI -->|"text, chips, answers,<br/>local weekday + time"| R
  R --> SAFE
  SAFE -->|"no red flag"| INTAKE
  INTAKE --> ADP --> LLM
  INTAKE --> CARE
  SAFE -->|"red flag"| R
  CARE --> R
  R --> ADP
  ADP --> DB
  ADP --> REDIS
  UI -->|"area name, not coordinates"| R
  GEO --- UI
  JOBS --> SRC
  JOBS --> DB
```

## Request flow for "find my care level"

The phone sends the text, any symptom buttons that were tapped, the insurance choice, and the local weekday and time. It never sends a location.

The API first checks the length. Anything over 1,000 characters is turned away with a clear message rather than cut short, because cutting could drop the one sentence that mattered.

Then the red-flag rules run on the raw text. If one fires, the API returns the emergency result right there and the AI is never called.

If nothing fires, the intake step asks the AI to turn the text into a fixed JSON shape: symptoms, when they started, and anything the user said they don't have. Pydantic validates the result. If it's invalid, the step retries once and then falls back to the tapped symptoms alone.

The red-flag rules run a second time, now on the structured symptoms and the follow-up answers. Finally the care-level rules pick the step on the ladder using the symptoms, the time of day, ASU clinic hours and the insurance. The AI can raise that level but never lower it.

The response carries the level, short reason codes, the ids of any rules that fired, and every fact used along with its source and `last_verified_at` date. The decision log keeps only the request id, rule ids, level and timings. It never keeps text.

## Code layout

```
apps/web            Next.js, TypeScript strict, Tailwind, shadcn/ui, MapLibre
apps/api
  app/routers       thin HTTP layer
  app/domain        pure rules and models, 100% branch coverage on safety
  app/adapters      LLM, Postgres, Redis, sources
  app/intake        LangGraph step (outside the safety path)
  app/jobs          nightly import command (run by GitHub Actions)
packages/api-client generated from OpenAPI
evals/              vignettes, harness, results/
data/seed/          hand-verified places, hours, ASU facts, medicine table
infra/              AWS SAM template, deploy config, CI
```

## Data model

```mermaid
erDiagram
  PLACE ||--o{ PLACE_HOURS : has
  PLACE {
    uuid id
    text name
    text kind "pharmacy | urgent_care | clinic | er | asu"
    geography location "POINT, GiST index"
    text area "tempe | phoenix | mesa"
    text phone
    text phone_source
    date phone_verified_at
    text osm_id
    text npi
    text source
    date last_verified_at
    bool stale
  }
  PLACE_HOURS {
    uuid place_id
    int weekday
    time opens
    time closes
    bool hand_verified
    text source
    date last_verified_at
  }
  CARE_FACT {
    text key "asu_clinic_hours, copay_urgent_care, ..."
    jsonb value
    text source_url
    date last_verified_at
    date review_by
  }
  INGREDIENT ||--o{ US_STATUS : has
  INGREDIENT ||--o{ BRAND_INGREDIENT : in
  BRAND ||--o{ BRAND_INGREDIENT : contains
  BRAND {
    uuid id
    text country "IN | CN | SA | TW"
    text brand_name
    text strength
    text source
    date last_verified_at
  }
  BRAND_INGREDIENT {
    uuid brand_id
    uuid ingredient_id
    text amount
  }
  INGREDIENT {
    uuid id
    text name "paracetamol"
    text us_name "acetaminophen"
    text rxcui
  }
  US_STATUS {
    uuid ingredient_id
    text strength
    text status "otc | rx"
    text source
    date last_verified_at
  }
  USAGE_COUNT {
    date day
    text care_level
    int count
  }
  ADMIN_USER ||--o{ AUDIT_LOG : writes
  AUDIT_LOG {
    uuid id
    uuid admin_id
    text table_name
    uuid row_id
    jsonb before
    jsonb after
    timestamptz at
  }
```

Rules:
- Hand-verified hours are never overwritten by an import with blank values.
- Every import runs in one transaction and swaps data in all at once.
- Any fact older than its `review_by` date shows "may be out of date" in the UI.

## API outline

| Method and path | Purpose | Notes |
|---|---|---|
| `POST /v1/intake` | Red-flag check, then AI extraction and follow-up questions | Streams progress events (Server-Sent Events): "checking", "reading", result. Emergency result returns before any AI call |
| `POST /v1/route` | Care-level decision from confirmed symptoms and answers | Pure rules, no AI. Target p95 under 300 ms |
| `GET /v1/places?area=tempe` | All places and hours for an area | The phone filters and sorts by distance. Cached |
| `GET /v1/medicines?country=IN&q=dolo` | Medicine lookup from the checked table | Exact and prefix match only, no fuzzy jump to a different product |
| `GET /v1/facts` | ASU hours, copays, crisis numbers with sources | Cached, also bundled into the app for offline use |
| `GET /healthz`, `GET /readyz` | Liveness and readiness | Readiness checks DB and Redis |
| `GET /v1/admin/stale` | Entries past their review date | Admin role only (Week 4) |
| `PATCH /v1/admin/places/{id}` | Edit hours or phone with source and date | Writes `AUDIT_LOG` |

The emergency path is never rate limited. The intake endpoint has a per-IP limit based on a hashed IP that's kept for 24 hours at most.

## Caching

| Data | Where | TTL |
|---|---|---|
| Places and hours by area | Redis and HTTP cache | 1 hour, cleared on import or admin edit |
| Care facts | Redis, plus a copy bundled into the web app | 24 hours |
| Medicine lookups | Redis | 24 hours |
| openFDA and RxNorm responses (during ingestion) | Redis | 7 days |
| LLM responses | Not cached | Text is never stored |

## Failure modes

| What fails | What the user sees | Safety effect |
|---|---|---|
| LLM slow (over 4 s), down, or invalid output twice | "Our assistant is unavailable. Pick the closest symptoms." Chips plus rules still give a result | Red-flag rules already ran. Level errs higher |
| Postgres down | Care result still works from bundled facts. Places shows "List unavailable, call 911 in an emergency" | Rules are in code, not in the DB |
| Redis down | Slower, no cache. Rate limit fails open, except the AI endpoint, which is capped by the provider spending limit | None |
| Stale or missing hours | "Hours may be out of date" and the checked date | Never shows "Open now" without a checked source |
| Phone offline | PWA shows the cached Care screen and Emergency screen. 911 and 988 are plain `tel:` links | Emergency calling never needs the server |
| Ingestion job fails | Old data stays. Admin stale report lists it | None |

There's a test that switches off both the database and Redis and checks that the red-flag rules still return the emergency result.

## Latency budget (find my care level, with AI)

| Step | Budget |
|---|---|
| Network, phone to API | 150 ms |
| Validation and first red-flag pass | 20 ms |
| AI extraction | 1,400 ms |
| Second red-flag pass and care-level rules | 30 ms |
| Facts lookup (cache hit) | 20 ms |
| Response and render | 200 ms |
| **Total p95 target** | **under 2 s** |

Without the AI step (an emergency, or the fallback path) the whole round trip should take under 500 ms.

## Privacy design

There are no accounts, trackers or third-party analytics. Location stays on the phone; the server only ever hears an area name like "tempe".

Symptom text lives in memory for the length of one request. It's never written to the database, logs, traces or error reports. Sentry, Langfuse and OpenTelemetry all run with scrubbers, and a canary test backs this up by sending a unique made-up phrase through the app and then searching every log and trace for it.

The only place text goes outside the app is to OpenAI, for extraction. The in-app notice names OpenAI and its retention period before the first submit.

What does get stored: daily counts of how many results landed on each care level, hashed IP addresses for rate limiting (deleted after 24 hours), and an audit log of admin edits.

## Data sources and licences

| Source | Used for | Licence or terms |
|---|---|---|
| NPPES NPI Registry | Clinic and pharmacy names | Public US government data |
| OpenStreetMap (Overpass) | Places and some hours | ODbL, attribution shown in the map |
| US Census Geocoder | Addresses to coordinates | Public US government service |
| openFDA, DailyMed, RxNorm | US drug names and OTC status | Public US government data |
| ASU Health Services and ASU plan pages | Clinic hours, phone numbers, copays | Facts cited with link and date |
| Hand-checked entries | About 20 pharmacies and clinics near ASU | Checked by phone or on the official site, with source and date |
| India and other brand names | Brand to ingredient | Hand-curated from cited sources, each row with its source |

## Hosting

Everything runs on free tiers. The web app is on Vercel. The API runs on AWS Lambda behind a Function URL, using the Lambda Web Adapter so FastAPI needs no changes. Postgres with PostGIS is on Neon, Redis is on Upstash, and GitHub Actions runs the nightly import. Lambda's cold start is a second or two, which fits inside the latency budget. More in [adr/0006](adr/0006-hosting.md).
