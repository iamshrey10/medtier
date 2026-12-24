# 6. Hosting

Accepted, December 2026

## Why this came up

I want this to cost nothing while I'm building it, and to respond quickly once other people are using it.

## What I decided

While building, everything runs on free tiers:

| Part | Where |
|---|---|
| Web app | Vercel |
| API | Render (free web service, Docker) |
| Database | Neon (free Postgres with PostGIS) |
| Cache and rate limits | Upstash Redis |
| Nightly data import | A scheduled GitHub Actions workflow |

Before I show the app to anyone else, whether testers, recruiters or a demo, the API moves to a host that stays awake.

## What this means

On Render's free plan, the first request after a quiet spell can take 30 to 60 seconds while the API wakes up. That's fine while I'm the only user. The 911 and 988 buttons are plain phone links, so they work even when the API is asleep. Because everything is in Docker and configured through environment variables, moving hosts later is a config change, not a code change.
