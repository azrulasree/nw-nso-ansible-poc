import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "ansible" / "filter_plugins"))
sys.path.insert(0, str(ROOT / "nso" / "packages" / "l3-interface" / "python"))
