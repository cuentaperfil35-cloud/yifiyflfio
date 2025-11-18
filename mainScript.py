#!/usr/bin/env python3
import os
from pathlib import Path
from datetime import datetime
import re

# ------------------------------
# Color hierarchy
# ------------------------------
LEVEL_COLORS = [
    "\033[94m",  # Blue
    "\033[96m",  # Cyan
    "\033[92m",  # Green
    "\033[93m",  # Yellow
    "\033[95m",  # Magenta
    "\033[91m",  # Red
]
RESET = "\033[0m"

def color_for_level(level):
    return LEVEL_COLORS[level % len(LEVEL_COLORS)]

# ------------------------------
# Human readable file size
# ------------------------------
def human_size(n: int) -> str:
    suffixes = ['B', 'KB', 'MB', 'GB', 'TB']
    i = 0
    num = float(n)
    while num >= 1024 and i < len(suffixes)-1:
        num /= 1024
        i += 1
    if i == 0:
        return f"{int(num)}{suffixes[i]}"
    return f"{num:.1f}{suffixes[i]}"

# ------------------------------
# Remove ANSI for TXT export
# ------------------------------
ANSI_RE = re.compile(r"\x1b\[[0-9;]*m")
def strip_ansi(text: str) -> str:
    return ANSI_RE.sub("", text)

# ------------------------------
# Tree Builder (FIXED)
# ------------------------------
def build_tree(path: Path, prefix: str = "", level: int = 0, output_lines=None):
    if output_lines is None:
        output_lines = []

    # Try to list directory contents safely
    try:
        entries = sorted(path.iterdir(), key=lambda e: e.name.lower())
    except Exception as e:
        line = f"{prefix}└── [unavailable] {path.name}   ({str(e)})"
        print(line)
        output_lines.append(strip_ansi(line))
        return output_lines

    for idx, entry in enumerate(entries):
        last = idx == len(entries) - 1
        connector = "└── " if last else "├── "
        next_prefix = prefix + ("    " if last else "│   ")

        # ---------- FOLDER ----------
        if entry.is_dir():
            color = color_for_level(level)
            line = f"{prefix}{connector}{color}📁 {entry.name}/{RESET}"
            print(line)
            output_lines.append(strip_ansi(line))
            build_tree(entry, next_prefix, level + 1, output_lines)

        # ---------- FILE ----------
        elif entry.is_file():
            # try:
            #     #size = human_size(entry.stat().st_size)
            #     #mtime = datetime.fromtimestamp(entry.stat().st_mtime).strftime("%Y-%m-%d %H:%M")
            #     #line = f"{prefix}{connector}📄 {entry.name}   ({size}, {mtime})"
            # except Exception:
            #     line = f"{prefix}{connector}📄 {entry.name}   (unavailable)"
            line = f"{prefix}{connector}📄 {entry.name}"
            print(line)
            output_lines.append(strip_ansi(line))

    return output_lines

# ------------------------------
# Main with auto TXT save
# ------------------------------
def map_directory(path):
    path = Path(path)

    if not path.exists():
        print("Error: path does not exist.")
        return

    print(f"\n📂 Mapping directory: {path}\n")

    output_lines = build_tree(path)

    # Save automatically
    output_file = Path("directory_tree.txt")
    output_file.write_text("\n".join(output_lines), encoding="utf-8")

    print(f"\n✅ Output saved automatically to: {output_file.resolve()}\n")


# ------------------------------
# Example usage (fixed path)
# ------------------------------
if __name__ == "__main__":
    # Use raw string for Windows paths
    map_directory(r"Z:\SP1_P1H_O1H\A_PROJECT_OVERVIEW")
