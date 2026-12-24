.PHONY: check api-check web-check hooks

check: api-check web-check

api-check:
	cd apps/api && uv run ruff check . && uv run ruff format --check . && uv run mypy && uv run pytest

web-check:
	pnpm lint && pnpm typecheck && pnpm test

hooks:
	git config core.hooksPath .githooks
