"""CLI for Knowledge Drift Detector (Ollama, no API key)."""
import sys
from pathlib import Path
from drift_engine import detect_drift
from formatter import format_drift_report

def main():
    if len(sys.argv) < 3:
        print("Usage: python main.py <old.txt> <new.txt>")
        sys.exit(1)
    old = Path(sys.argv[1]).read_text(encoding="utf-8", errors="replace")
    new = Path(sys.argv[2]).read_text(encoding="utf-8", errors="replace")
    report = detect_drift(old, new)
    print(format_drift_report(report))

if __name__ == "__main__":
    main()
