.PHONY: check api-check web-check

check: api-check web-check

api-check:
	cd apps/api && uv run ruff check . && uv run ruff format --check . && uv run mypy && uv run pytest

web-check:
	pnpm lint && pnpm typecheck
