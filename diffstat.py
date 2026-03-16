#!/usr/bin/env python3
"""diffstat - Unified diff statistics and summary. Zero deps."""
import sys, re, os

def parse_diff(text):
    files = []
    current = None
    
    for line in text.splitlines():
        if line.startswith("diff --git") or line.startswith("--- a/") and current is None:
            m = re.search(r'a/(.+?) b/(.+)', line)
            if m:
                current = {"name": m.group(2), "added": 0, "removed": 0, "binary": False}
        elif line.startswith("+++ b/") and current:
            current["name"] = line[6:]
        elif line.startswith("Binary files"):
            if current: current["binary"] = True
            else: current = {"name": "binary", "added": 0, "removed": 0, "binary": True}
            files.append(current); current = None
        elif current:
            if line.startswith("+") and not line.startswith("+++"):
                current["added"] += 1
            elif line.startswith("-") and not line.startswith("---"):
                current["removed"] += 1
            elif line.startswith("diff --git"):
                files.append(current)
                m = re.search(r'a/(.+?) b/(.+)', line)
                current = {"name": m.group(2) if m else "?", "added": 0, "removed": 0, "binary": False}
    
    if current: files.append(current)
    return files

def cmd_stat(args):
    if args and os.path.isfile(args[0]):
        with open(args[0]) as f: text = f.read()
    elif not sys.stdin.isatty():
        text = sys.stdin.read()
    else:
        print("Usage: diffstat stat <diff_file> or git diff | diffstat stat"); sys.exit(1)
    
    files = parse_diff(text)
    if not files: print("No changes found"); return
    
    total_add = sum(f["added"] for f in files)
    total_rem = sum(f["removed"] for f in files)
    max_changes = max(f["added"] + f["removed"] for f in files) or 1
    width = 30
    
    for f in files:
        changes = f["added"] + f["removed"]
        if f["binary"]:
            print(f"  {f['name']:40s} | Bin")
            continue
        bar_len = int(changes / max_changes * width) if max_changes else 0
        add_len = int(f["added"] / max_changes * width) if max_changes else 0
        rem_len = bar_len - add_len
        bar = "\033[32m" + "+" * add_len + "\033[31m" + "-" * rem_len + "\033[0m"
        print(f"  {f['name']:40s} | {changes:4d} {bar}")
    
    print(f"\n  {len(files)} file(s), \033[32m+{total_add}\033[0m / \033[31m-{total_rem}\033[0m")

CMDS = {"stat": cmd_stat, "s": cmd_stat}

if __name__ == "__main__":
    args = sys.argv[1:]
    if not args or args[0] in ("-h","--help"):
        print("diffstat - Diff statistics")
        print("Usage: git diff | diffstat stat")
        print("       diffstat stat changes.patch")
        sys.exit(0)
    cmd = args[0]
    if cmd in CMDS: CMDS[cmd](args[1:])
    else: cmd_stat(args)
