import re
import sys


def ts(s):
    h, m, sec = s.split(":")
    return int(h) * 3600 + int(m) * 60 + float(sec)


def words(path):
    text = open(path, encoding="utf-8").read()
    out = []
    for block in text.split("\n\n"):
        lines = block.strip().split("\n")
        if not lines or "-->" not in lines[0]:
            continue
        start_s, end_s = lines[0].split(" --> ")
        start = ts(start_s)
        if ts(end_s.split()[0]) - start < 0.05 or len(lines) < 2:
            continue
        for line in lines[-1:]:
            first, *rest = re.split(r"<(\d\d:\d\d:\d\d\.\d+)>", line)
            out.append((start, re.sub(r"</?c>", "", first).strip()))
            for i in range(0, len(rest), 2):
                out.append((ts(rest[i]), re.sub(r"</?c>", "", rest[i + 1]).strip()))
    return [(t, w) for t, chunk in out for w in chunk.split()]


if __name__ == "__main__":
    for t, w in words(sys.argv[1]):
        print(f"{t:.2f}\t{w}")
