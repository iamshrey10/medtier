# 1. Rules before AI

Accepted, December 2026

## Why this came up

MedTier gives advice to people who might be in real danger. Language models are good at reading messy text, but they can miss a warning sign or talk it down, and their behaviour shifts from one version to the next. I didn't want an emergency to depend on that.

## What I decided

Fixed red-flag rules read the raw text before the AI is called, and they read the AI's structured output again afterwards. The rules live in `domain/`, do no I/O, and must have 100% branch coverage. The AI only pulls out symptoms. It can raise the care level but never lower it.

## What this means

Emergency answers come back fast and still work when the AI is down. The cost is that the rules need careful phrase lists, including Indian English and Hinglish, and a clinician has to review them. Red-flag recall is a CI gate, so one missed test case blocks a deploy.
