#!/usr/bin/env python3
"""conftest — tambahkan root proyek ke sys.path agar `import src.*` bekerja
meski pytest dijalankan dari folder lain."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
