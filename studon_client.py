#!/usr/bin/env python3
"""studon_client.py was the name of studon_kit.py until 2026-12.

Aliases, menu entries and cron lines written before the rename start this file,
and `python3 studon_client.py ...` is in muscle memory, so it stays: run as a
script it runs studon_kit.py, imported it is the studon_kit module. Running
`studon_kit.py --install` replaces what still points here.
"""
import os
import runpy
import sys

if __name__ == "__main__":
    sys.argv[0] = os.path.join(os.path.dirname(os.path.abspath(__file__)), "studon_kit.py")
    runpy.run_path(sys.argv[0], run_name="__main__")
else:
    import studon_kit

    sys.modules[__name__] = studon_kit
