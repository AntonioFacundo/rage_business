#!/usr/bin/env python3
"""
Rage Business CLI launcher.

Run from the repo root:
  python rage.py project:init
  python rage.py entity:new user

Or from any directory with --root:
  python rage.py --root /path/to/project project:init
"""

import os
import sys

# Resolve path to rage_business_toolkit/rage.py
_SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
_TOOLKIT_DIR = os.path.join(_SCRIPT_DIR, "rage_business_toolkit")
_TOOLKIT_MAIN = os.path.join(_TOOLKIT_DIR, "rage.py")

# Prefer rage_business_toolkit/rage.py
if os.path.isfile(_TOOLKIT_MAIN):
    _MAIN_SCRIPT = _TOOLKIT_MAIN
else:
    _MAIN_SCRIPT = os.path.join(_SCRIPT_DIR, "rage.py")

if not os.path.isfile(_MAIN_SCRIPT):
    print("error: rage_business_toolkit/rage.py not found", file=sys.stderr)
    sys.exit(1)

# Run the CLI
with open(_MAIN_SCRIPT) as f:
    code = compile(f.read(), _MAIN_SCRIPT, "exec")
    sys.path.insert(0, _SCRIPT_DIR)
    exec(code, {"__name__": "__main__", "__file__": _MAIN_SCRIPT})
