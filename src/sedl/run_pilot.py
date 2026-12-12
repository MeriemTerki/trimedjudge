"""Backward-compatible entry point. Prefer: python -m sedl.run"""

from .run import main

if __name__ == "__main__":
    main()
