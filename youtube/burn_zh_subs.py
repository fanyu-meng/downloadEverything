import re
import subprocess
import sys

BAR_Y0, BAR_Y1 = 785, 950
BAR_START = 2.9
FONT_SIZE = 84

ASS_HEADER = f"""[Script Info]
ScriptType: v4.00+
PlayResX: 1920
PlayResY: 1080
WrapStyle: 2

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Default,PingFang SC,{FONT_SIZE},&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,1,0,0,0,100,100,0,0,1,0,0,5,40,40,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""


def ass_time(srt_time):
    h, m, rest = srt_time.split(":")
    s, ms = rest.split(",")
    return f"{int(h)}:{m}:{s}.{int(ms) // 10:02}"


def srt_to_ass(srt, ass):
    pos = f"{{\\pos(960,{(BAR_Y0 + BAR_Y1) // 2})}}"
    events = []
    for block in open(srt, encoding="utf-8").read().strip().split("\n\n"):
        lines = block.split("\n")
        start, end = lines[1].split(" --> ")
        text = "\\N".join(lines[2:])
        events.append(f"Dialogue: 0,{ass_time(start)},{ass_time(end)},Default,,0,0,0,,{pos}{text}")
    with open(ass, "w", encoding="utf-8") as f:
        f.write(ASS_HEADER + "\n".join(events) + "\n")


def burn(video, srt, out):
    ass = re.sub(r"\.srt$", ".ass", srt)
    srt_to_ass(srt, ass)
    escaped = ass.replace("\\", "\\\\").replace(":", "\\:").replace("'", "\\'")
    vf = (
        f"drawbox=x=0:y={BAR_Y0}:w=iw:h={BAR_Y1 - BAR_Y0}:color=black@1:t=fill"
        f":enable='gte(t,{BAR_START})',subtitles=filename='{escaped}'"
    )
    subprocess.run(
        ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", video, "-vf", vf,
         "-c:v", "libx264", "-crf", "20", "-preset", "medium", "-c:a", "copy", out],
        check=True,
    )
    print(f"wrote {out}")


if __name__ == "__main__":
    burn(*sys.argv[1:4])
