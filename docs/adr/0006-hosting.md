# 6. Hosting

Accepted, December 2026

## Why this came up

I want this to cost nothing while I'm building it, and to answer quickly even when nobody has used it for a while. Someone checking a fever at 2 AM shouldn't sit through a 30-second wake-up.

## What I decided

| Part | Where |
|---|---|
| Web app | Vercel (free) |
| API | AWS Lambda, reached through a Lambda Function URL |
| Database | Neon (free Postgres with PostGIS) |
| Cache and rate limits | Upstash Redis (free) |
| Nightly data import | A scheduled GitHub Actions workflow |

FastAPI runs on Lambda unchanged through the AWS Lambda Web Adapter, which also supports streamed responses. I'm using a Function URL rather than API Gateway because API Gateway isn't part of AWS's always-free allowance, while Function URLs cost nothing beyond Lambda itself. The setup is described in an AWS SAM template, and GitHub Actions deploys it using short-lived credentials (OIDC), so no AWS keys are stored anywhere.

The first thing set up in the AWS account is a budget alert at $1.

## What this means

Lambda's always-free allowance is 1 million requests and 400,000 GB-seconds of compute a month, far more than this project needs, so the API should cost nothing. A cold start takes a second or two instead of the 30 to 60 seconds of a sleeping free server, so there's no need to pay for an always-on host before demos.

The catch is a bit more setup than a one-click host, and an AWS account with a card on file. The 911 and 988 buttons are plain phone links, so they work whatever happens to the API.
