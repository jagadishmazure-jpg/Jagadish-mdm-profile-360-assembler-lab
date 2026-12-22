"""Demo for Jagadish-mdm-profile-360-assembler-lab. Run: python3 scripts/demo.py"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from profile360.data import demo
if __name__ == "__main__":
    print(demo())
