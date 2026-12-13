.PHONY: test-upload upload build test install format lint

build:
	rm -rf dist
	uv build

test-upload: build
	uv publish --index testpypi

upload: build
	uv publish

test:
	uv run pytest

install:
	git config --local core.hooksPath .githooks
	uv sync

format:
	uv run ruff check --fix .
	uv run ruff format .

lint:
	uv run ruff check .
	uv run ruff format --check .
