"""Settings and the Ollama call shared by both scripts."""
import json
import os
import urllib.error
import urllib.request
from pathlib import Path

MODEL = os.environ.get("WH_MODEL", "gemma4:12b")
DATA_DIR = Path(os.environ.get("WH_DATA", "~/Downloads/40k-core-rules-text")).expanduser()
URL = "http://127.0.0.1:11434/api/generate"


def ollama(body):
    body = {**body, "stream": False}
    request = urllib.request.Request(URL, json.dumps(body).encode())
    try:
        with urllib.request.urlopen(request, timeout=600) as response:
            return json.load(response)
    except urllib.error.HTTPError as error:
        raise SystemExit(f"Ollama error: {error.read().decode()}")
    except urllib.error.URLError:
        raise SystemExit("Cannot reach Ollama. Open the Ollama app and try again.")
