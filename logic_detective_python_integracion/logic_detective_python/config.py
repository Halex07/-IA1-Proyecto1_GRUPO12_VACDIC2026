from pathlib import Path
import os
BASE_DIR = Path(__file__).resolve().parent
PROLOG_FILE = Path(os.getenv("PROLOG_FILE", BASE_DIR / "logic_detective.pl")).resolve()
