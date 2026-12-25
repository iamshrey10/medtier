# MedTier

**The right level of care.**
*AI-powered healthcare navigation* for international students at ASU.

When you're new to the US and you get sick, the hardest part is often knowing where to go. Can it wait? Should you see a pharmacist, call the ASU clinic, go to urgent care, or head to the ER? And what will each of those cost on the student health plan?

MedTier is a phone web app that answers that one question. You describe what's wrong in your own words, and it gives you a single next step with the cost and a button to call.

> This is a work in progress and not ready for real medical use. The safety rules still need a review by a clinician.

## Where the AI fits in

I call it AI-powered, so here is exactly what that means.

The AI has one job: it reads what you typed and pulls out the symptoms, which you then confirm. That's it. It does not decide where you should go.

Before the AI ever sees your text, a set of fixed, tested rules looks for warning signs like chest pain, trouble breathing or thoughts of self-harm. If one shows up, you get 911, 988 or the ER straight away. After the AI step, the same kind of rules pick your level of care, and the AI can't push that level down.

The app never tells you what illness you have and never gives medicine doses. It doesn't save what you type, and your location stays on your phone.

## What's in it

- **Care** - describe your symptoms and get one next step, with what it costs and who to call.
- **Places** - pharmacies, urgent care and ASU clinics nearby, with opening hours that show when they were last checked.
- **Medicines** - look up a medicine from India, China, Saudi Arabia or Taiwan and see its US name and whether you need a prescription here.
- **Learn** - short explanations of how US healthcare works.

## Docs

- [Why I'm building this](docs/IDEA.md)
- [Product spec](docs/PRD.md)
- [Architecture](docs/ARCHITECTURE.md)
- [Safety rules and how accuracy is measured](docs/SAFETY.md)
- [Design](docs/DESIGN.md)
- [Rolling back a bad deploy](docs/ROLLBACK.md)
- [Decision records](docs/adr/)

## Built with

Next.js, TypeScript and Tailwind on the front end. FastAPI with Python 3.14 and Pydantic on the back end. PostgreSQL with PostGIS, Redis, the OpenAI API for symptom extraction, and GitHub Actions.

## Running the checks

You need [uv](https://docs.astral.sh/uv/), Node 22 and pnpm.

```bash
pnpm install
make check
```

Run `make hooks` once to turn on the commit message check in `.githooks/`.

`make check` runs ruff, mypy and the API tests (with the 100% branch coverage gate), then eslint, prettier, the TypeScript type check and the web unit tests.

To try the app locally, start the API and the web app in two terminals:

```bash
cd apps/api && uv run uvicorn app.main:app --port 8000
pnpm --filter @medtier/web dev
```

Then open http://localhost:3000. For the database, copy `apps/api/.env.example` to `apps/api/.env`, set `DATABASE_URL` to your Neon connection string, and run `uv run alembic upgrade head` in `apps/api`. `/healthz` says the API is up and `/readyz` says it can reach the database. The care route never needs the database, so it keeps working if the database is down. The web app calls `NEXT_PUBLIC_API_URL` (default `http://localhost:8000`), and the API accepts requests from the origins in `MEDTIER_CORS_ORIGINS` (default `http://localhost:3000`).
