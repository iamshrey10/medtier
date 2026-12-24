# 7. Every fact has a source and a date

Accepted, December 2026

## Why this came up

Phone numbers, opening hours, copays and whether a drug needs a prescription all change. A wrong fact in a health app can send someone to a closed pharmacy at midnight, or worse.

## What I decided

Every phone number, set of hours, cost, legal claim and medicine entry stores a `source` and a `last_verified_at` date, and the app shows both. About 20 places near ASU get checked by hand. The nightly import is never allowed to overwrite hand-checked hours with blanks. Anything past its review date shows "may be out of date".

## What this means

Seeding the data takes more work, and keeping it fresh needs a small admin screen later on. In return, anyone using or reviewing the app can see exactly where each fact came from.
