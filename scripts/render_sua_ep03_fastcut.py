#!/usr/bin/env python3
"""sua-ep03 (수아 3편 · 지하철 개찰구) — 22초 빠른 템포 · 한·영 병기 자막 프리뷰 렌더러.

적은 클립(720×1280, 5초×6컷)만으로 "빠른 템포 21.5초 + 한·영 병기 자막 +
핵심 한국어 강조 + Recap 카드" 프리뷰를 만든다. (새 영상 재생성·크레딧 0)

  cut01 0.0–3.4   카드 태그 → 삑! 빨간 X 훅
  cut02           사용 안 함 (0.2초 뒤 수아 얼굴이 다른 사람으로 바뀌는 드리프트 컷)
  cut03 0.4s 프리즈 스냅줌 + 4.2s   "Stop! 여기서 팁!" (윙크 프레임 고정 → 재생)
  cut04 5.0s      노란 HELP 버튼 → 핵심 한국어 ① "잘못 찍었어요!"
  cut05 5.0s      역무원 도움 → 초록 화살표 ✅ → 핵심 한국어 ② "도와주세요! / 감사합니다!"
  cut06 3.5s      상반신 크롭(1.35×, 하체/치마 블러 프레임 밖) + @suakoreahacks Recap 카드

타임라인(30fps): 0.00 | 3.40 | 8.00 | 13.00 | 18.00 | 21.50 (645프레임)

필요 도구: python3 + Pillow(PIL) + ffmpeg/ffprobe

사용 예:
    python3 scripts/render_sua_ep03_fastcut.py --input-dir assets/sua-ep03
    python3 scripts/render_sua_ep03_fastcut.py --input-dir downloads/sua-ep03-dreamina \
        --output output/sua-ep03-fastcut-v2.mp4 --sheet output/fastcut_v2_sheet.png
    python3 scripts/render_sua_ep03_fastcut.py --input-dir assets/sua-ep03 --dry-run
"""

from __future__ import annotations

import argparse
import json
import math
import random
import re
import shutil
import struct
import subprocess
import sys
import tempfile
import wave
from pathlib import Path

try:
    from PIL import Image, ImageDraw, ImageFont
except ImportError:  # pragma: no cover
    Image = None  # type: ignore

REPO_ROOT = Path(__file__).resolve().parent.parent

W, H, FPS = 720, 1280, 30
OUT_W, OUT_H = W, H
TOTAL_DUR = 21.5
DEFAULT_OUTPUT = "output/sua-ep03-fastcut-v2.mp4"
PREVIEW_CRF = 21
AMBIENCE_DB = -12.0          # 원본 오디오 = 배경 앰비언스로 낮춤
LOUDNORM_I = -14.0
LOUDNORM_TP = -1.5
LOUDNORM_LRA = 11
HANDLE = "@suakoreahacks"

# ---------------------------------------------------------------- 타임라인
# final_start, final_end, source, ss(원본 시작), dur(원본 사용 길이), 비고
SEG01_END = 3.40
SEG02_END = 8.00   # cut03: 0.4s 프리즈 스냅줌 + 4.2s 재생
SEG03_END = 13.00  # cut04
SEG04_END = 18.00  # cut05
TOTAL_DUR = 21.50  # cut06 3.5s

CUT03_FREEZE = 0.40
CUT03_FREEZE_AT = 0.25     # 윙크 + 검지 프레임
CUT03_PLAY_DUR = 4.20      # 0.25 → 4.45
CUT03_SNAP_ZOOM = 0.10     # 0.4초 동안 1.00 → 1.10× 스냅 줌

CUT06_SS = 1.50
CUT06_DUR = 3.50
CUT06_ZOOM = 1.35          # 1.25~1.4× 상반신 리프레이밍
CUT06_CROP_Y0 = 170        # 원본 기준 위쪽 170px(천장) 잘라냄 → 얼굴을 위쪽 1/3에, 어깨~허리까지 보이게
CUT06_CROP_XANCHOR = 0.44  # 좌우 크롭 기준점 (수아·엠마 두 사람 중심)

# ---------------------------------------------------------------- 색
IVORY = (247, 241, 227)
CREAM = (252, 248, 238)
CRIMSON = (168, 20, 47)
CRIMSON_DEEP = (120, 12, 34)
GOLD = (255, 211, 92)
GOLD_SOFT = (255, 228, 150)
DARK = (24, 19, 16)
WHITE = (255, 255, 255)
GREEN = (24, 158, 90)

# ---------------------------------------------------------------- 자막 블록
# kind: cap(일반 자막) / phrase(핵심 한국어 강조) / recap / brand
# pos: bottom(기본) | top (cut05: 아래쪽 초록 화살표·게이트를 가리지 않게 위로)
BLOCKS = [
    dict(kind="cap", start=0.20, end=1.75, kr="삑! — 빨간 X", en="Beep! — Red X.",
         kr_size=62, en_size=34),
    dict(kind="cap", start=1.75, end=3.32, kr="카드가 안 찍힌다", en="The card won't read.",
         kr_size=58, en_size=34),
    dict(kind="cap", start=3.43, end=5.95, kr="Stop! 여기서 팁!", en="Wait — Quick Korea Tip!",
         tag="TIP TIME", kr_size=62, en_size=34),
    dict(kind="cap", start=5.95, end=7.96, kr="한국어 한마디면 끝!", en="One Korean phrase fixes it.",
         kr_size=56, en_size=32),
    dict(kind="cap", start=8.15, end=9.55, kr="노란 HELP 버튼 누르고 →",
         en="Press the yellow HELP button, then say:", kr_size=46, en_size=30),
    dict(kind="phrase", start=9.55, end=12.96, tag="핵심 한국어 ①", kr="잘못 찍었어요!",
         rom="(Jal-mot jji-geo-sseo-yo!)", en="I tapped the wrong gate!"),
    dict(kind="cap", start=13.12, end=14.55, kr="역무원이 와서 해결!", en="Station staff helps you out.",
         pos="top", kr_size=52, en_size=32),
    dict(kind="phrase", start=14.55, end=16.35, tag="핵심 한국어 ②", kr="도와주세요!",
         rom="(Do-wa-ju-se-yo!)", en="Help me, please!", pos="top"),
    dict(kind="phrase", start=16.35, end=17.96, tag="핵심 한국어 ②", kr="감사합니다!",
         rom="(Gam-sa-ham-ni-da!)", en="Thank you!", pos="top"),
    dict(kind="recap", start=18.00, end=TOTAL_DUR),
]

# 확인 시트 6장 (3×2) — 한글 깨짐 없음 + cut06 상반신 크롭 검증용
SHEET_FRAMES = [
    (1.20, "cut01 1.2s · 훅: 삑! 빨간 X"),
    (3.62, "cut03 3.62s · Stop! 여기서 팁!"),
    (6.90, "cut03 6.9s · 한국어 한마디면 끝!"),
    (10.90, "cut04 10.9s · 잘못 찍었어요!"),
    (15.30, "cut05 15.3s · 도와주세요!"),
    (20.20, "cut06 20.2s · 상반신+Recap"),
]

PREFERRED_FONT_FILES = (
    "/usr/share/fonts/pickle-hwp/NotoSansCJKkr-Regular.ttf",
    "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
    "/usr/share/fonts/truetype/noto/NotoSansCJK-Regular.ttc",
    "/usr/share/fonts/google-noto-cjk/NotoSansCJK-Regular.ttc",
    "/System/Library/Fonts/AppleSDGothicNeo.ttc",
    "C:/Windows/Fonts/malgun.ttf",
)


class RenderError(RuntimeError):
    pass


def run(cmd, capture=True):
    res = subprocess.run(
        cmd,
        stdout=subprocess.PIPE if capture else None,
        stderr=subprocess.PIPE if capture else None,
        text=True,
    )
    if capture and res.returncode != 0:
        tail = "\n".join((res.stderr or "").strip().splitlines()[-12:])
        raise RenderError(f"command failed ({res.returncode}): {' '.join(cmd[:6])} …\n{tail}")
    return res


def require_tools():
    missing = [t for t in ("ffmpeg", "ffprobe") if shutil.which(t) is None]
    if missing:
        raise RenderError(
            "ffmpeg/ffprobe를 찾을 수 없습니다: " + ", ".join(missing) + "\n"
            "  · macOS: brew install ffmpeg\n"
            "  · Windows: winget install Gyan.FFmpeg\n"
            "  · Ubuntu/Debian: sudo apt install ffmpeg"
        )
    if Image is None:
        raise RenderError("Pillow(PIL)가 필요합니다:  pip install pillow")


def find_font(cli_font: str | None) -> str:
    if cli_font and Path(cli_font).exists():
        return cli_font
    for p in PREFERRED_FONT_FILES:
        if Path(p).exists():
            return p
    if shutil.which("fc-match"):
        res = subprocess.run(
            ["fc-match", "-f", "%{file}", ":lang=ko"], capture_output=True, text=True
        )
        if res.returncode == 0 and Path(res.stdout.strip()).exists():
            return res.stdout.strip()
    raise RenderError("한국어 폰트를 찾지 못했습니다. --font /경로/NotoSansCJKkr-Regular.ttf 로 지정하세요.")


def probe(path: Path) -> dict:
    res = run(["ffprobe", "-v", "error", "-print_format", "json", "-show_format", "-show_streams", str(path)])
    info = json.loads(res.stdout or "{}")
    v = next(s for s in info["streams"] if s["codec_type"] == "video")
    a = next((s for s in info["streams"] if s["codec_type"] == "audio"), None)
    return {
        "duration": float(info["format"]["duration"]),
        "vcodec": v.get("codec_name"),
        "width": v.get("width"),
        "height": v.get("height"),
        "fps": v.get("r_frame_rate"),
        "acodec": a.get("codec_name") if a else None,
        "size": int(info["format"]["size"]),
        "frames": v.get("nb_frames"),
    }


def loudness(path: Path) -> dict:
    res = subprocess.run(
        ["ffmpeg", "-hide_banner", "-nostats", "-i", str(path), "-af",
         f"loudnorm=I={LOUDNORM_I}:TP={LOUDNORM_TP}:LRA={LOUDNORM_LRA}:print_format=json",
         "-f", "null", "-"],
        capture_output=True, text=True,
    )
    m = re.search(r"\{\s*\"input_i\".*?\}", res.stderr, re.S)
    if not m:
        raise RenderError("loudnorm 측정 실패")
    return json.loads(m.group(0))


# ============================================================ PIL 오버레이
class TextPainter:
    def __init__(self, font_path: str):
        self.font_path = font_path
        self._cache: dict[int, ImageFont.FreeTypeFont] = {}

    def font(self, size: int):
        if size not in self._cache:
            self._cache[size] = ImageFont.truetype(self.font_path, size)
        return self._cache[size]

    def width(self, text: str, size: int) -> float:
        return self.font(size).getlength(text)

    def fit_size(self, text: str, size: int, max_w: int) -> int:
        while size > 18 and self.width(text, size) > max_w:
            size -= 2
        return size

    def text(self, d: ImageDraw.ImageDraw, xy, text, size, fill, anchor="mm", bold=0,
             outline=0, outline_fill=None):
        """bold: 0=regular, 1~3 = 같은 색 외곽선으로 글자를 두껍게(가짜 볼드)."""
        f = self.font(size)
        sw = bold
        kw = {}
        if outline:
            kw = dict(stroke_width=outline, stroke_fill=outline_fill)
            d.text(xy, text, font=f, fill=fill, anchor=anchor, **kw)
            if sw:  # 외곽선 위에 볼드 보정
                for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    d.text((xy[0] + dx, xy[1] + dy), text, font=f, fill=fill, anchor=anchor)
        else:
            d.text(xy, text, font=f, fill=fill, anchor=anchor, stroke_width=sw,
                   stroke_fill=fill if sw else None)


def new_overlay():
    return Image.new("RGBA", (W, H), (0, 0, 0, 0))


def rounded(d: ImageDraw.ImageDraw, box, radius, fill=None, outline=None, width=1):
    d.rounded_rectangle(box, radius=radius, fill=fill, outline=outline, width=width)


def draw_cap_block(p: TextPainter, b: dict) -> Image.Image:
    im = new_overlay()
    d = ImageDraw.Draw(im)
    top_pos = b.get("pos", "bottom") == "top"
    kr, en = b["kr"], b.get("en")
    max_w = 600

    kr_size = p.fit_size(kr, b.get("kr_size", 54), max_w)
    en_size = p.fit_size(en, b.get("en_size", 32), max_w) if en else 0

    kr_w = p.width(kr, kr_size)
    en_w = p.width(en, en_size) if en else 0
    tag = b.get("tag")
    tag_size = 22 if tag else 0
    tag_h = 34 if tag else 0

    pad_x, pad_y = 30, 22
    gap = 12
    inner_w = max(kr_w, en_w, 200)
    box_w = int(min(W - 40, max(360, inner_w + pad_x * 2 + 14)))
    content_h = kr_size * 1.16 + (gap + en_size * 1.25 if en else 0)
    box_h = int(content_h + pad_y * 2 + (tag_h + 6 if tag else 0))

    x0 = (W - box_w) // 2
    x1 = x0 + box_w
    if top_pos:
        y0 = 110
        y1 = y0 + box_h
    else:
        y1 = 1222
        y0 = y1 - box_h

    rounded(d, (x0, y0, x1, y1), 26, fill=DARK + (182,), outline=IVORY + (70,), width=2)
    # 왼쪽 크림슨 강조 바
    rounded(d, (x0 + 10, y0 + 16, x0 + 17, y1 - 16), 4, fill=CRIMSON + (255,))

    cx = (x0 + x1) // 2 + 4
    cy = y0 + pad_y
    if tag:
        tw = int(p.width(tag, tag_size)) + 26
        tx0 = x0 + 24
        rounded(d, (tx0, y0 - 17, tx0 + tw, y0 + 19), 17, fill=CRIMSON + (255,),
                outline=GOLD + (255,), width=2)
        p.text(d, (tx0 + tw // 2, y0 + 1), tag, tag_size, WHITE, anchor="mm", bold=1)
        cy += tag_h + 6

    kr_y = cy + kr_size * 1.16 / 2
    p.text(d, (cx, kr_y), kr, kr_size, WHITE, anchor="mm", bold=2)
    if en:
        en_y = cy + kr_size * 1.16 + gap + en_size * 1.25 / 2
        p.text(d, (cx, en_y), en, en_size, GOLD_SOFT, anchor="mm", bold=1)
    return im


def draw_phrase_block(p: TextPainter, b: dict) -> Image.Image:
    """핵심 한국어 강조 — 크림슨 카드 + 골드 테두리."""
    im = new_overlay()
    d = ImageDraw.Draw(im)
    top_pos = b.get("pos", "bottom") == "top"
    tag, kr, rom, en = b["tag"], b["kr"], b["rom"], b["en"]

    box_w = 664
    x0 = (W - box_w) // 2
    x1 = x0 + box_w
    pad_top, pad_bot = 20, 20

    tag_size = 28
    kr_size = p.fit_size(kr, 84, box_w - 56)
    rom_size = p.fit_size(rom, 30, box_w - 50)
    en_size = p.fit_size(en, 36, box_w - 50)

    tag_h = 38
    kr_h = kr_size * 1.14
    rom_h = rom_size * 1.5
    en_h = en_size * 1.32
    box_h = int(pad_top + tag_h + 8 + kr_h + 2 + rom_h + 2 + en_h + pad_bot)

    if top_pos:
        y0 = 96
        y1 = y0 + box_h
    else:
        y1 = 1226
        y0 = y1 - box_h

    # 그림자
    rounded(d, (x0 + 4, y0 + 6, x1 + 4, y1 + 6), 30, fill=(0, 0, 0, 110))
    rounded(d, (x0, y0, x1, y1), 30, fill=CRIMSON + (248,), outline=GOLD + (255,), width=4)

    cx = (x0 + x1) // 2
    y = y0 + pad_top
    # 태그 줄: 왼쪽 "핵심 한국어 ①", 오른쪽 "KEY PHRASE"
    p.text(d, (x0 + 30, y + tag_h / 2), tag, tag_size, GOLD, anchor="lm", bold=2)
    p.text(d, (x1 - 30, y + tag_h / 2 + 1), "KEY KOREAN", 20, IVORY + (215,), anchor="rm", bold=1)
    y += tag_h + 8

    p.text(d, (cx, y + kr_h / 2), kr, kr_size, WHITE, anchor="mm", bold=3,
           outline=3, outline_fill=CRIMSON_DEEP + (255,))
    y += kr_h + 2
    p.text(d, (cx, y + rom_h / 2), rom, rom_size, GOLD + (255,), anchor="mm", bold=1)
    y += rom_h + 2
    p.text(d, (cx, y + en_h / 2), en, en_size, IVORY + (255,), anchor="mm", bold=1)
    return im


def draw_check(d: ImageDraw.ImageDraw, cx: int, cy: int, r: int, color, width: int):
    d.line([(cx - r * 0.55, cy + r * 0.02), (cx - r * 0.12, cy + r * 0.46), (cx + r * 0.62, cy - r * 0.42)],
           fill=color, width=width, joint="curve")


def draw_recap(p: TextPainter) -> Image.Image:
    im = new_overlay()
    d = ImageDraw.Draw(im)
    x0, x1 = 34, W - 34
    y0, y1 = 762, 1238
    # 그림자 + 아이보리 카드 + 크림슨 왼쪽 바
    rounded(d, (x0 + 4, y0 + 8, x1 + 4, y1 + 8), 32, fill=(0, 0, 0, 120))
    rounded(d, (x0, y0, x1, y1), 32, fill=IVORY + (250,), outline=CRIMSON + (255,), width=4)
    rounded(d, (x0 + 14, y0 + 20, x0 + 26, y1 - 20), 6, fill=CRIMSON + (255,))

    lx = x0 + 46
    rx = x1 - 26
    # 헤더
    p.text(d, (lx, y0 + 44), "Recap", 42, CRIMSON, anchor="lm", bold=3)
    w_recap = p.width("Recap", 42)
    p.text(d, (lx + w_recap + 14, y0 + 46), "· 지하철 개찰구 오류", 30, DARK, anchor="lm", bold=2)
    p.text(d, (rx, y0 + 48), HANDLE, 22, CRIMSON + (235,), anchor="rm", bold=1)
    d.line([(lx, y0 + 80), (rx, y0 + 80)], fill=CRIMSON + (120,), width=2)

    items = [
        ("1", "잘못 찍었어요!", "(Jal-mot jji-geo-sseo-yo) · Wrong gate tap"),
        ("2", "도움 버튼(HELP) 누르기", "Press the yellow HELP button"),
        ("3", "15분 내 재승차", "Re-tap within 15 min  (역·카드별 상이 · varies)"),
    ]
    yy = y0 + 100
    row_h = 112
    for num, kr, sub in items:
        cy = yy + 30
        d.ellipse((lx, cy - 22, lx + 44, cy + 22), fill=CRIMSON + (255,))
        p.text(d, (lx + 22, cy + 1), num, 28, WHITE, anchor="mm", bold=2)
        kr_size = p.fit_size(kr, 34, rx - (lx + 60))
        p.text(d, (lx + 58, yy + 20), kr, kr_size, DARK, anchor="lm", bold=2)
        p.text(d, (lx + 58, yy + 62), sub, 22, (92, 78, 66, 255), anchor="lm", bold=0)
        if num != "3":
            d.line([(lx + 58, yy + row_h - 4), (rx, yy + row_h - 4)], fill=(180, 165, 150, 110), width=1)
        yy += row_h
    return im


def draw_brand(p: TextPainter) -> Image.Image:
    """cut01·cut03 상단 우측 핸들 워터마크."""
    im = new_overlay()
    d = ImageDraw.Draw(im)
    txt = HANDLE
    tw = p.width(txt, 22)
    rounded(d, (W - tw - 56, 40, W - 20, 84), 22, fill=DARK + (130,))
    p.text(d, (W - 38, 63), txt, 22, IVORY + (235,), anchor="rm", bold=1)
    return im


# ============================================================ 효과음 (합성)
SR = 48000


def _env(i, n, attack=0.005, decay=6.0):
    t = i / SR
    a = min(1.0, t / attack) if attack > 0 else 1.0
    return a * math.exp(-decay * t)


def synth_beep_err(dur=0.18, f=760.0):
    """개찰구 오류음 '삑!' — 사각파 + 약간의 하강."""
    n = int(dur * SR)
    out = []
    ph = 0.0
    for i in range(n):
        t = i / SR
        freq = f * (1.0 - 0.22 * t / dur)
        ph += 2 * math.pi * freq / SR
        sq = 0.6 * math.sin(ph) + 0.25 * math.sin(3 * ph) + 0.15 * math.sin(5 * ph)
        out.append(sq * _env(i, n, 0.004, 9.0) * 0.9)
    return out


def synth_whoosh(dur=0.22, seed=1):
    rnd = random.Random(seed)
    n = int(dur * SR)
    out = []
    lp = 0.0
    for i in range(n):
        t = i / dur
        env = math.sin(math.pi * min(1.0, max(0.0, t))) ** 2
        x = rnd.uniform(-1, 1)
        lp = lp + 0.18 * (x - lp)
        out.append(lp * env * 0.8)
    return out


def synth_ding(dur=0.6, freqs=(1318.5, 1975.5), decay=6.5):
    n = int(dur * SR)
    out = []
    for i in range(n):
        t = i / SR
        s = 0.6 * math.sin(2 * math.pi * freqs[0] * t) + 0.4 * math.sin(2 * math.pi * freqs[1] * t)
        out.append(s * _env(i, n, 0.004, decay) * 0.7)
    return out


def synth_boop(dur=0.16, f0=520.0, f1=760.0):
    n = int(dur * SR)
    out = []
    ph = 0.0
    for i in range(n):
        t = i / SR
        freq = f0 + (f1 - f0) * (t / dur)
        ph += 2 * math.pi * freq / SR
        out.append(math.sin(ph) * _env(i, n, 0.01, 7.0) * 0.7)
    return out


def synth_arpeggio(notes=(880.0, 1108.7, 1318.5), step=0.09, dur=0.55):
    n = int((step * len(notes) + dur) * SR)
    out = [0.0] * n
    for k, f in enumerate(notes):
        st = int(k * step * SR)
        seg = synth_ding(dur=dur, freqs=(f, f * 1.5), decay=7.5)
        for i, v in enumerate(seg):
            if st + i < n:
                out[st + i] += v * 0.6
    return out


def synth_tick(dur=0.05, f=1100.0):
    n = int(dur * SR)
    return [math.sin(2 * math.pi * f * i / SR) * _env(i, n, 0.001, 60.0) * 0.6 for i in range(n)]


def build_sfx(path: Path, dur: float):
    total = int(dur * SR)
    L = [0.0] * total
    R = [0.0] * total

    def add(sig, at, gain_db=0.0, pan=0.0):
        g = 10 ** (gain_db / 20.0)
        st = int(at * SR)
        gl = g * min(1.0, 1.0 - pan)
        gr = g * min(1.0, 1.0 + pan)
        for i, v in enumerate(sig):
            j = st + i
            if 0 <= j < total:
                L[j] += v * gl
                R[j] += v * gr

    # 타임라인 기준 큐 (drafts/sua-ep03-edit-guide.md SFX 큐시트와 동일)
    add(synth_beep_err(0.20, 760), 0.14, -11.0)            # cut01 카드 태그 → 삑!
    add(synth_beep_err(0.16, 660), 2.44, -13.0)            # 두 번째 태그 → 또 삑!
    add(synth_whoosh(0.22, seed=3), 3.22, -16.0)           # cut03 진입 스냅
    add(synth_tick(0.05, 1200), 3.40, -12.0)               # 프리즈 임팩트
    add(synth_ding(0.5, (1568.0, 2349.3), 8.0), 3.42, -15.0)  # '띵' 프리즈 벨
    add(synth_whoosh(0.16, seed=5), 3.80, -20.0)           # 재생 시작
    add(synth_tick(0.05, 980), 8.00, -18.0)                # cut04 컷
    add(synth_boop(0.16, 520, 760), 10.50, -12.0)          # HELP 버튼 '뿌잉'
    add(synth_tick(0.05, 980), 13.00, -18.0)               # cut05 컷
    add(synth_ding(0.5, (1174.7, 1760.0), 6.0), 15.42, -10.0)  # 초록 화살표 '띠딩'
    add(synth_whoosh(0.18, seed=7), 17.84, -18.0)          # cut06 컷
    add(synth_arpeggio(), 18.02, -17.0)                    # Recap 등장 화음

    # 마스터 소프트 리미터 + 페이드아웃(마지막 0.35s)
    peak = max(max(abs(v) for v in L), max(abs(v) for v in R), 1e-6)
    ceil = 0.90
    if peak > ceil:
        k = ceil / peak
        L = [v * k for v in L]
        R = [v * k for v in R]
    fo = int(0.35 * SR)
    for i in range(fo):
        g = 1.0 - i / fo
        L[total - 1 - i] *= g
        R[total - 1 - i] *= g

    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        frames = bytearray()
        for l, r in zip(L, R):
            frames += struct.pack("<hh", int(max(-1, min(1, l)) * 32767), int(max(-1, min(1, r)) * 32767))
        wf.writeframes(bytes(frames))


# ============================================================ 영상 세그먼트
def build_segments(inp: Path, tmp: Path):
    """720×1280 · 30fps · yuv420p 세그먼트 5개(무음) → joined.mp4"""
    enc = ["-an", "-c:v", "libx264", "-crf", "14", "-preset", "fast", "-pix_fmt", "yuv420p",
           "-r", str(FPS), "-video_track_timescale", "15360"]

    segs = []

    # 1) cut01 0.0–3.4
    out1 = tmp / "seg1_cut01.mp4"
    run(["ffmpeg", "-y", "-v", "error", "-ss", "0", "-t", str(SEG01_END), "-i", str(inp / "cut01.mp4"),
         "-vf", f"fps={FPS},scale={W}:{H}:flags=lanczos,setsar=1,format=yuv420p,trim=duration={SEG01_END},setpts=PTS-STARTPTS",
         *enc, str(out1)])
    segs.append(out1)

    # 2) cut03: 0.4s 프리즈 스냅줌 + 4.2s 재생
    freeze_png = tmp / "cut03_freeze.png"
    run(["ffmpeg", "-y", "-v", "error", "-ss", str(CUT03_FREEZE_AT), "-i", str(inp / "cut03.mp4"),
         "-frames:v", "1", str(freeze_png)])
    fr = tmp / "seg2a_freeze.mp4"
    zexpr = f"(1+{CUT03_SNAP_ZOOM}*t/{CUT03_FREEZE})"
    run(["ffmpeg", "-y", "-v", "error", "-loop", "1", "-framerate", str(FPS), "-t", str(CUT03_FREEZE),
         "-i", str(freeze_png),
         "-vf", (f"scale=w='trunc(iw*{zexpr}/2)*2':h='trunc(ih*{zexpr}/2)*2':eval=frame:flags=lanczos,"
                 f"crop={W}:{H}:(iw-{W})/2:(ih-{H})*0.36,"
                 f"fps={FPS},setsar=1,format=yuv420p,"
                 f"trim=duration={CUT03_FREEZE},setpts=PTS-STARTPTS"),
         *enc, str(fr)])
    pl = tmp / "seg2b_play.mp4"
    run(["ffmpeg", "-y", "-v", "error", "-ss", str(CUT03_FREEZE_AT), "-t", str(CUT03_PLAY_DUR),
         "-i", str(inp / "cut03.mp4"),
         "-vf", f"fps={FPS},scale={W}:{H}:flags=lanczos,setsar=1,format=yuv420p,trim=duration={CUT03_PLAY_DUR},setpts=PTS-STARTPTS",
         *enc, str(pl)])
    out2 = tmp / "seg2_cut03.mp4"
    run(["ffmpeg", "-y", "-v", "error", "-i", str(fr), "-i", str(pl),
         "-filter_complex", "[0:v][1:v]concat=n=2:v=1:a=0[v]", "-map", "[v]", *enc, str(out2)])
    segs.append(out2)

    # 3) cut04 0.0–5.0
    out3 = tmp / "seg3_cut04.mp4"
    run(["ffmpeg", "-y", "-v", "error", "-ss", "0", "-t", "5.0", "-i", str(inp / "cut04.mp4"),
         "-vf", f"fps={FPS},scale={W}:{H}:flags=lanczos,setsar=1,format=yuv420p,trim=duration=5.0,setpts=PTS-STARTPTS",
         *enc, str(out3)])
    segs.append(out3)

    # 4) cut05 0.0–5.0
    out4 = tmp / "seg4_cut05.mp4"
    run(["ffmpeg", "-y", "-v", "error", "-ss", "0", "-t", "5.0", "-i", str(inp / "cut05.mp4"),
         "-vf", f"fps={FPS},scale={W}:{H}:flags=lanczos,setsar=1,format=yuv420p,trim=duration=5.0,setpts=PTS-STARTPTS",
         *enc, str(out4)])
    segs.append(out4)

    # 5) cut06: 1.35× 상반신 크롭 (하체/치마 블러 → 프레임 밖 + Recap 카드 아래로)
    z = CUT06_ZOOM
    sw, sh = int(round(W * z / 2) * 2), int(round(H * z / 2) * 2)
    cx = int(round((sw - W) * CUT06_CROP_XANCHOR))
    cy = int(round(CUT06_CROP_Y0 * z))
    out5 = tmp / "seg5_cut06.mp4"
    run(["ffmpeg", "-y", "-v", "error", "-ss", str(CUT06_SS), "-t", str(CUT06_DUR), "-i", str(inp / "cut06.mp4"),
         "-vf", (f"fps={FPS},scale={sw}:{sh}:flags=lanczos,crop={W}:{H}:{cx}:{cy},"
                 f"setsar=1,format=yuv420p,trim=duration={CUT06_DUR},setpts=PTS-STARTPTS"),
         *enc, str(out5)])
    segs.append(out5)

    joined = tmp / "joined.mp4"
    cmd = ["ffmpeg", "-y", "-v", "error"]
    for s in segs:
        cmd += ["-i", str(s)]
    cmd += ["-filter_complex", "".join(f"[{i}:v]" for i in range(len(segs))) + f"concat=n={len(segs)}:v=1:a=0[v]",
            "-map", "[v]", *enc, str(joined)]
    run(cmd)
    return joined, {"cut06_scale": (sw, sh), "cut06_crop_xy": (cx, cy)}


def build_ambience(inp: Path, tmp: Path):
    """원본 오디오를 세그먼트와 같은 길이로 잘라 이어붙이고 -12dB로 낮춘다."""
    # cut03: 0.4s 무음(프리즈) + 4.2s 원본
    sil = tmp / "sil.m4a"
    run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i",
         "anullsrc=channel_layout=stereo:sample_rate=48000", "-t", str(CUT03_FREEZE),
         "-c:a", "aac", "-b:a", "192k", str(sil)])
    a1 = tmp / "a1.m4a"
    run(["ffmpeg", "-y", "-v", "error", "-ss", "0", "-t", str(SEG01_END), "-i", str(inp / "cut01.mp4"),
         "-vn", "-af", f"aresample=48000,atrim=duration={SEG01_END},asetpts=PTS-STARTPTS", "-c:a", "aac", "-b:a", "192k", str(a1)])
    a2p = tmp / "a2p.m4a"
    run(["ffmpeg", "-y", "-v", "error", "-ss", str(CUT03_FREEZE_AT), "-t", str(CUT03_PLAY_DUR), "-i", str(inp / "cut03.mp4"),
         "-vn", "-af", f"aresample=48000,atrim=duration={CUT03_PLAY_DUR},asetpts=PTS-STARTPTS", "-c:a", "aac", "-b:a", "192k", str(a2p)])
    a3 = tmp / "a3.m4a"
    run(["ffmpeg", "-y", "-v", "error", "-ss", "0", "-t", "5.0", "-i", str(inp / "cut04.mp4"),
         "-vn", "-af", "aresample=48000,atrim=duration=5.0,asetpts=PTS-STARTPTS", "-c:a", "aac", "-b:a", "192k", str(a3)])
    a4 = tmp / "a4.m4a"
    run(["ffmpeg", "-y", "-v", "error", "-ss", "0", "-t", "5.0", "-i", str(inp / "cut05.mp4"),
         "-vn", "-af", "aresample=48000,atrim=duration=5.0,asetpts=PTS-STARTPTS", "-c:a", "aac", "-b:a", "192k", str(a4)])
    a5 = tmp / "a5.m4a"
    run(["ffmpeg", "-y", "-v", "error", "-ss", str(CUT06_SS), "-t", str(CUT06_DUR), "-i", str(inp / "cut06.mp4"),
         "-vn", "-af", f"aresample=48000,atrim=duration={CUT06_DUR},asetpts=PTS-STARTPTS", "-c:a", "aac", "-b:a", "192k", str(a5)])

    parts = [a1, sil, a2p, a3, a4, a5]
    cmd = ["ffmpeg", "-y", "-v", "error"]
    for p in parts:
        cmd += ["-i", str(p)]
    cmd += ["-filter_complex",
            "".join(f"[{i}:a]" for i in range(len(parts))) + f"concat=n={len(parts)}:v=0:a=1,volume={AMBIENCE_DB}dB,"
            f"atrim=duration={TOTAL_DUR},aformat=channel_layouts=stereo[a]",
            "-map", "[a]", "-c:a", "pcm_s16le", "-ar", "48000", "-ac", "2", str(tmp / "ambience.wav")]
    run(cmd)
    return tmp / "ambience.wav"


# ============================================================ 최종 조립
def converge_audio(mixed: Path, tmp: Path):
    """선형 게인 + 룩어헤드 리미터(limit 0.78 = -2.15 dBFS → AAC 후에도 TP ≤ -1.5)로
    -14 LUFS에 맞춘다. 게인을 3~4회 보정해 목표 ±0.25 LU 안으로 수렴시킨다."""
    m = loudness(mixed)
    gain = LOUDNORM_I - float(m["input_i"])
    out = tmp / "audio_final.wav"
    lv = m
    for _ in range(5):
        run(["ffmpeg", "-y", "-v", "error", "-i", str(mixed), "-filter_complex",
             f"[0:a]volume={gain:.2f}dB,alimiter=limit=0.78:level=false:attack=5:release=50:latency=true,"
             f"aresample=48000,atrim=duration={TOTAL_DUR}[a]",
             "-map", "[a]", "-c:a", "pcm_s16le", "-ar", "48000", "-ac", "2", str(out)])
        lv = loudness(out)
        diff = LOUDNORM_I - float(lv["input_i"])
        if abs(diff) <= 0.2:
            break
        gain += diff
    return out, {"gain_db": gain, "pre_i": float(m["input_i"]), "pre_tp": float(m["input_tp"]),
                 "post_i": float(lv["input_i"]), "post_tp": float(lv["input_tp"])}


def final_render(joined: Path, overlays: list[dict], audio_wav: Path,
                 out_path: Path):
    """overlays: [{png, bbox(x0,y0,x1,y1), start, end, fade_from}] — bbox 크기로 잘라 메모리 절약."""
    n = len(overlays)
    cmd = ["ffmpeg", "-y", "-v", "error", "-i", str(joined)]
    for ov in overlays:
        dur = ov["end"] - ov["start"] + 0.2
        cmd += ["-loop", "1", "-framerate", str(FPS), "-t", f"{dur:.3f}", "-i", str(ov["png"])]
    cmd += ["-i", str(audio_wav)]  # index n+1

    flow = []
    # 화이트 플래시 (컷03 진입 3.40s, 0.14s): filter_complex 내 lavfi 소스
    flow.append(f"color=c=white:s={W}x{H}:r={FPS}:d=0.14,format=rgba,"
                f"fade=t=out:st=0:d=0.14:alpha=1,setpts=PTS+{SEG01_END}/TB[flash]")
    flow.append(f"[0:v]fps={FPS},format=yuv420p[v0]")
    for i, ov in enumerate(overlays):
        idx = i + 1
        st = ov["start"]
        if ov.get("fade_from") is not None:
            flow.append(f"[{idx}:v]format=rgba,setpts=PTS+{st:.3f}/TB,"
                        f"fade=t=in:st={st:.3f}:d=0.25:alpha=1[ov{i}]")
        else:
            flow.append(f"[{idx}:v]format=rgba,setpts=PTS+{st:.3f}/TB[ov{i}]")
    flow.append(f"[v0][flash]overlay=0:0:enable='between(t,{SEG01_END},{SEG01_END + 0.14})':eof_action=pass[v1]")
    prev = "v1"
    for i, ov in enumerate(overlays):
        x0, y0 = ov["bbox"][0], ov["bbox"][1]
        en = f"between(t,{ov['start']:.3f},{ov['end']:.3f})"
        flow.append(f"[{prev}][ov{i}]overlay={x0}:{y0}:enable='{en}':eof_action=pass[v{i + 2}]")
        prev = f"v{i + 2}"

    # 오디오는 converge_audio()에서 이미 -14 LUFS / TP 제한을 맞춘 wav를 그대로 매핑
    cmd += ["-filter_complex", ";".join(flow),
            "-map", f"[{prev}]", "-map", f"{n + 1}:a",
            "-c:v", "libx264", "-preset", "medium", "-crf", str(PREVIEW_CRF), "-profile:v", "high",
            "-pix_fmt", "yuv420p", "-r", str(FPS), "-g", "60",
            "-c:a", "aac", "-b:a", "128k", "-ar", "48000", "-ac", "2",
            "-t", str(TOTAL_DUR), "-movflags", "+faststart", str(out_path)]
    run(cmd)


# ============================================================ 확인 시트
def build_sheet(video: Path, sheet_path: Path, tmp: Path):
    cols, rows = 3, 2
    cw, ch = 360, 640
    label_h = 38
    sheet = Image.new("RGB", (cols * cw, rows * (ch + label_h)), (12, 12, 12))
    d = ImageDraw.Draw(sheet)
    font_path = FONT_FILE or PREFERRED_FONT_FILES[0]
    try:
        lf = ImageFont.truetype(font_path, 20)
    except Exception:
        lf = ImageFont.load_default()
    for i, (t, label) in enumerate(SHEET_FRAMES[: cols * rows]):
        fpath = tmp / f"sheet_{i}.png"
        run(["ffmpeg", "-y", "-v", "error", "-ss", f"{t:.3f}", "-i", str(video), "-frames:v", "1",
             "-vf", f"scale={cw}:{ch}:flags=lanczos", str(fpath)])
        im = Image.open(fpath).convert("RGB")
        x = (i % cols) * cw
        y = (i // cols) * (ch + label_h)
        d.rectangle((x, y, x + cw, y + label_h), fill=(18, 18, 18))
        d.text((x + 10, y + 9), label, font=lf, fill=(245, 242, 232))
        sheet.paste(im, (x, y + label_h))
    sheet.save(sheet_path)
    return sheet_path


# ============================================================ main
FONT_FILE: str | None = None


def main(argv=None) -> int:
    global FONT_FILE
    ap = argparse.ArgumentParser(description="수아 EP03 22초 빠른 템포·한영 자막 프리뷰 렌더러")
    ap.add_argument("--input-dir", default="assets/sua-ep03", help="cut01~06.mp4 가 있는 폴더 (없으면 input/sua-ep03)")
    ap.add_argument("--output", default=DEFAULT_OUTPUT)
    ap.add_argument("--font", default=None, help="한국어 폰트 파일 경로 (기본: 자동 감지)")
    ap.add_argument("--sheet", default=None, help="6프레임 3×2 확인 시트 PNG 저장 경로 (선택)")
    ap.add_argument("--keep-temp", action="store_true")
    ap.add_argument("--dry-run", action="store_true", help="타임라인·큐시트만 출력")
    args = ap.parse_args(argv)

    inp = Path(args.input_dir)
    if not inp.is_dir():
        alt = REPO_ROOT / "input/sua-ep03"
        if alt.is_dir() and args.input_dir == "assets/sua-ep03":
            inp = alt

    # 타임라인 요약
    tl = [
        ("cut01", 0.0, SEG01_END, 0.0, SEG01_END, "훅: 카드 태그 → 삑! 빨간 X"),
        ("cut03", SEG01_END, SEG02_END, CUT03_FREEZE_AT, CUT03_FREEZE_AT + CUT03_PLAY_DUR,
         f"프리즈 {CUT03_FREEZE}s 스냅줌 ×1.00→1.{int(CUT03_SNAP_ZOOM * 100):02d} + 재생 {CUT03_PLAY_DUR}s"),
        ("cut04", SEG02_END, SEG03_END, 0.0, 5.0, "HELP 버튼 → 핵심 한국어 ① 잘못 찍었어요!"),
        ("cut05", SEG03_END, SEG04_END, 0.0, 5.0, "역무원 도움 → 초록 화살표 → 도와주세요!/감사합니다!"),
        ("cut06", SEG04_END, TOTAL_DUR, CUT06_SS, CUT06_SS + CUT06_DUR,
         f"상반신 크롭 {CUT06_ZOOM}× (y0={CUT06_CROP_Y0}px) + Recap 카드"),
    ]
    print("== 수아 EP03 빠른 템포 타임라인 (30fps, 720×1280) ==")
    for name, a, b, ss, se, note in tl:
        print(f"  {name}: {a:5.2f}–{b:5.2f}s ({b - a:.2f}s, {round((b - a) * FPS):3d}f)  원본 {ss:.2f}–{se:.2f}s  | {note}")
    print(f"  합계: {TOTAL_DUR:.2f}s / {round(TOTAL_DUR * FPS)}프레임 · cut02는 사용하지 않음(드리프트 회피)")
    if args.dry_run:
        return 0

    require_tools()
    FONT_FILE = find_font(args.font)
    print(f"  폰트: {FONT_FILE}")

    for c in ("cut01", "cut03", "cut04", "cut05", "cut06"):
        p = inp / f"{c}.mp4"
        if not p.exists():
            raise RenderError(f"입력 클립이 없습니다: {p}")
    print("  입력:", ", ".join(f"{c}.mp4 {probe(inp / f'{c}.mp4')['duration']:.2f}s" for c in ("cut01", "cut03", "cut04", "cut05", "cut06")))

    out_path = Path(args.output)
    if not out_path.is_absolute():
        out_path = (Path.cwd() / out_path).resolve()
    out_path.parent.mkdir(parents=True, exist_ok=True)

    tmp = Path(tempfile.mkdtemp(prefix="sua_ep03_fc2_"))
    try:
        # 1) 오버레이 PNG — bbox 크기로 잘라 저장 (메모리 절약). cut01·cut03에는 핸들 워터마크 합성
        p = TextPainter(FONT_FILE)
        brand = draw_brand(p)
        overlays = []
        for i, b in enumerate(BLOCKS):
            if b["kind"] == "cap":
                im = draw_cap_block(p, b)
            elif b["kind"] == "phrase":
                im = draw_phrase_block(p, b)
            elif b["kind"] == "recap":
                im = draw_recap(p)
            else:
                raise RenderError(b["kind"])
            if b["start"] < SEG02_END and b["kind"] != "recap":
                im.alpha_composite(brand)
            bbox = im.getbbox()
            if bbox is None:
                raise RenderError(f"빈 오버레이: {b}")
            crop = im.crop(bbox)
            img_path = tmp / f"ov_{i:02d}_{b['kind']}.png"
            crop.save(img_path)
            overlays.append(dict(
                png=img_path, bbox=bbox, start=b["start"], end=b["end"],
                fade_from=b["start"] if b["kind"] == "recap" else None,
            ))

        # 2) 세그먼트 + concat
        joined, geo = build_segments(inp, tmp)
        print(f"  cut06 크롭: scale={geo['cut06_scale']} crop_xy={geo['cut06_crop_xy']}")

        # 4) 오디오: 원본 앰비언스 -12dB + 합성 SFX → loudnorm
        amb = build_ambience(inp, tmp)
        sfx = tmp / "sfx.wav"
        build_sfx(sfx, TOTAL_DUR)
        mixed = tmp / "mixed.wav"
        run(["ffmpeg", "-y", "-v", "error", "-i", str(amb), "-i", str(sfx), "-filter_complex",
             "[0:a][1:a]amix=inputs=2:normalize=0:duration=first,atrim=duration=" + str(TOTAL_DUR) + "[a]",
             "-map", "[a]", "-c:a", "pcm_s16le", "-ar", "48000", "-ac", "2", str(mixed)])
        # 1차 측정 → 선형 게인 + 리미터로 -14 LUFS 수렴
        audio_final, ast = converge_audio(mixed, tmp)
        print(f"  오디오: 믹스 {ast['pre_i']:.2f} LUFS / TP {ast['pre_tp']:.2f} dBTP → 게인 {ast['gain_db']:+.2f} dB "
              f"→ {ast['post_i']:.2f} LUFS / TP {ast['post_tp']:.2f} dBTP")

        # 5) 최종 렌더
        final_render(joined, overlays, audio_final, out_path)

        # 6) 검증
        info = probe(out_path)
        lv = loudness(out_path)
        size_mb = info["size"] / (1024 * 1024)
        print("\n== 최종 검증 ==")
        print(f"  파일    : {out_path}")
        print(f"  길이    : {info['duration']:.3f}s  (프레임 {info['frames']})")
        print(f"  해상도  : {info['width']}×{info['height']}  fps={info['fps']}  vcodec={info['vcodec']}  acodec={info['acodec']}")
        print(f"  용량    : {size_mb:.2f} MB")
        print(f"  음량    : {float(lv['input_i']):.2f} LUFS  TP {float(lv['input_tp']):.2f} dBTP  LRA {float(lv['input_lra']):.1f}")
        print(f"  믹스 전 : {ast['pre_i']:.2f} LUFS  TP {ast['pre_tp']:.2f} dBTP (게인 {ast['gain_db']:+.2f} dB + 리미터)")

        ok = True
        if abs(info["duration"] - TOTAL_DUR) > 0.08:
            print("  [FAIL] 길이가 목표(21.5s)와 다릅니다"); ok = False
        if (info["width"], info["height"]) != (W, H):
            print("  [FAIL] 해상도 불일치"); ok = False
        if info["vcodec"] != "h264" or info["acodec"] != "aac":
            print("  [FAIL] 코덱 불일치"); ok = False
        if size_mb > 10.0:
            print("  [FAIL] 용량 10MB 초과"); ok = False
        if not (LOUDNORM_I - 0.8 <= float(lv["input_i"]) <= LOUDNORM_I + 0.8):
            print("  [WARN] 통합 음량이 -14 LUFS ±0.8 범위를 벗어났습니다")
        if float(lv["input_tp"]) > -1.0:
            print("  [WARN] True Peak가 -1 dBTP를 넘습니다")
        print("  결과:", "PASS" if ok else "FAIL")

        if args.sheet:
            sp = Path(args.sheet)
            sp.parent.mkdir(parents=True, exist_ok=True)
            build_sheet(out_path, sp, tmp)
            print(f"  확인 시트: {sp}")

        if not ok:
            return 1

        if args.keep_temp:
            print(f"  임시 폴더 유지: {tmp}")
        return 0
    finally:
        if not args.keep_temp:
            shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    try:
        sys.exit(main())
    except RenderError as e:
        print(f"ERROR: {e}", file=sys.stderr)
        sys.exit(1)
