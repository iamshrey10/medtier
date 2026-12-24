# 4. AI provider for symptom extraction

Accepted, December 2026

## Why this came up

The AI reads health-related text, so the provider's data terms matter a lot. Free tiers that can use what you send to improve their products were never an option.

## What I decided

I'm using the OpenAI API with a small, fast model, and every request sets `store=false`. There's a hard monthly spending limit in the OpenAI dashboard and a request cap in the code. The adapter sits behind one interface, so if measurements ever point to a different provider, switching is a config change. The model has to answer in a strict JSON schema, which Pydantic validates.

## What this means

The in-app notice names OpenAI and explains that it may keep text for up to 30 days for abuse monitoring and doesn't train on it. Every eval run records the model name and how long it took. Before settling on a model, I'll measure real response times against the two-second budget.
