import os
import sys
import subprocess

from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

ROOT = Path(__file__).parent
DL = ROOT / "downloads"

HF_HOME = DL / "hf"

os.environ["HF_HOME"] = str(HF_HOME)
os.environ["TRANSFORMERS_CACHE"] = str(HF_HOME)
os.environ["HUGGINGFACE_HUB_CACHE"] = str(HF_HOME)

os.environ["HF_TOKEN"] = os.getenv("HF_TOKEN", "")
os.environ["HF_HUB_DISABLE_SYMLINKS_WARNING"] = "1"

DL.mkdir(exist_ok=True)
HF_HOME.mkdir(exist_ok=True)

subprocess.run(
    [sys.executable, "watchdog.py"],
    cwd=ROOT
)