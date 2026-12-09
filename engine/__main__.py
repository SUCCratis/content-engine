"""Allow `uv run python -m engine <command>` as a clean alias for `python -m engine.cli`."""

from engine.cli import main

if __name__ == "__main__":
    raise SystemExit(main())
