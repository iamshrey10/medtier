# 5. No RAG, and LangGraph only for the intake step

Accepted, December 2026

## Why this came up

An early version of the plan had RAG with pgvector, LangChain and n8n in it. But MedTier's facts are a small table I check by hand, not a pile of documents to search through.

## What I decided

No pgvector, RAG, LangChain or n8n. LangGraph runs just the intake step: pull out the symptoms, then ask up to two follow-up questions. It sits outside the safety path. I tested it on Python 3.14.7 and it worked, and CI will keep testing it. If it ever breaks, the intake step can be plain Python behind the same interface.

## What this means

Fewer moving parts, and no risk of a retrieval mistake putting a wrong medical fact on screen. A machine-learning red-flag classifier is a separate project for later. It will only ever be allowed to raise the level, and it will be tested on cases written by other people.
