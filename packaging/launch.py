"""Standalone Windows entrypoint; also used by PyInstaller."""
from chatlens.main import main

if __name__ == "__main__":
    raise SystemExit(main())
