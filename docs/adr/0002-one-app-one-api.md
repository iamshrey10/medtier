# 2. One web app, one API, one database

Accepted, December 2026

## Why this came up

I'm building this alone in four weeks. Microservices or Kubernetes would mostly give me more things to run and debug.

## What I decided

Next.js with strict TypeScript for the web app, FastAPI on Python 3.14 with Pydantic for the API, PostgreSQL with PostGIS for data, and Redis for caching and rate limits. The nightly data import is a command that GitHub Actions runs on a schedule. The TypeScript client is generated from the API's OpenAPI schema, so the two sides can't drift apart.

## What this means

It's easy to deploy, test and explain. Keeping the rules, evals and AI code all in Python helps too. The trade-off is two things to deploy, the web app and the API, instead of one.
