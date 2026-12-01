from pathlib import Path

def load_theme(name):
    path = Path(__file__).with_name(f"{name}.qss")
    return path.read_text(encoding="utf-8")
