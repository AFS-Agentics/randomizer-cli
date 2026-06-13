"""
Allow `python -m rand_cli` to work.
"""
from .cli import main

if __name__ == "__main__":
    import sys
    sys.exit(main())
