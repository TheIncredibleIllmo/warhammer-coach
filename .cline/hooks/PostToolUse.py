#!/usr/bin/env python3
import runpy
import sys
from pathlib import Path

hook = Path(__file__).resolve().parents[2] / ".agents/hooks/agent_hook.py"
sys.argv = [str(hook), "cline", "post"]
runpy.run_path(str(hook), run_name="__main__")
