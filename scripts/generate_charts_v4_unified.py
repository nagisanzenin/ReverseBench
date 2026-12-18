#!/usr/bin/env python3
"""Backward-compatible wrapper forwarding to skills/reversebench/scripts/generate_charts_v4_unified.py."""
from pathlib import Path
import runpy, sys

_TARGET = Path(__file__).resolve().parent.parent / 'skills' / 'reversebench' / 'scripts' / 'generate_charts_v4_unified.py'
if str(_TARGET.parent) not in sys.path:
    sys.path.insert(0, str(_TARGET.parent))
if __name__ == '__main__':
    runpy.run_path(str(_TARGET), run_name='__main__')
else:
    from generate_charts_v4_unified import *  # noqa: F401,F403
