#!/usr/bin/env python3
"""ep01 — 편의점 삼각김밥 건설 현장: 최종 1080×1920 렌더링 스크립트.

Python 표준 라이브러리 + ffmpeg/ffprobe만으로 동작한다.
1단계(컷 정규화)  cut01~04를 하나씩 1080×1920(lanczos 업스케일 + 약한 unsharp), 30fps CFR,
                  yuv420p, 48kHz 스테레오로 통일해 임시 폴더에 저장 (한 번에 한 컷만 처리)
2단계(오디오)     컷 사이 audio acrossfade → (선택) 효과음 믹스 → (선택) 루프 테일 →
                  loudnorm(I=-14:TP=-2.0:LRA=11)으로 -14 LUFS·True Peak -1 dBTP 이하에 맞춤 (측정→보정 루프)
3단계(영상 조립)  컷 사이 0.2초 크로스디졸브(xfade) → (선택) 루프 테일 → (선택) 자막 번인 →
                  최종 H.264/AAC · +faststart 출력

사용 예:
    python3 scripts/render_ep01.py --input-dir assets/ep01
    python3 scripts/render_ep01.py --input-dir assets/ep01 --loop-tail
    python3 scripts/render_ep01.py --input-dir assets/ep01 --subtitles scripts/ep01-subtitles.srt
    python3 scripts/render_ep01.py --input-dir assets/ep01 --sfx-dir assets/ep01/sfx
"""

from __future__ import annotations

import argparse
import json
import math
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent

CUT_NAMES = ("cut01", "cut02", "cut03", "cut04")
WIDTH, HEIGHT, FPS = 1080, 1920, 30
XFADE = 0.2
UNSHARP = "unsharp=3:3:0.5:3:3:0.0"
LOUDNORM_TARGET = -14.0
# AAC 인코딩에서 True Peak가 0.4~0.5dB 올라가는 것을 감안해 -1.5 대신 -2.0으로 여유를 둔다
# (최종 mp4 True Peak를 -1 dBTP 이하로 지키기 위함)
LOUDNORM_TP = -2.0
LOUDNORM_LRA = 11
DEFAULT_OUTPUT = "output/ep01-final-1080x1920.mp4"
DEFAULT_SUBS = "scripts/ep01-subtitles.srt"

# 한국어 자막 폰트 우선순위 (오픈 라이선스 우선)
PREFERRED_FONTS = (
    "Pretendard",
    "Noto Sans KR",
    "Noto Sans CJK KR",
    "NanumGothic",
    "Nanum Gothic",
    "Apple SD Gothic Neo",
    "Malgun Gothic",
    "Source Han Sans KR",
)

# --sfx-dir 없이 렌더링해도 이 타임코드만 보고 효과음을 직접 얹을 수 있게 안내한다.
SFX_PLAN = (
    (0.00, "손가락 훅 — 낮은 '톡' + 서브 베이스 스웰 (프레임 0부터 손끝이 이미 프레임 안)"),
    (1.20, "무전 '삐빅' + 경고등 틱 — 작업자 비상 대피"),
    (5.10, "크레인 와이어 윙윙 + 김 바스락 ASMR — 김 시트 인양"),
    (10.10, "참깨 '촤아아' + 카운트다운 '삐-삐-빕' — 띠지 마감 축포"),
    (14.90, "완성 '띠링' + 손인사 — 진열대 공개"),
    (18.50, "손끝 재등장 — 낮은 스웰, 루프 경계(마지막 0.2초)에는 새 SFX를 걸지 않는다"),
)

AUDIO_EXTS = {".wav", ".mp3", ".m4a", ".aac", ".ogg", ".flac"}


class RenderError(RuntimeError):
    pass


def run(cmd: list[str], capture: bool = True) -> subprocess.CompletedProcess:
    return subprocess.run(
        cmd,
        stdout=subprocess.PIPE if capture else None,
        stderr=subprocess.PIPE if capture else None,
        text=True,
    )


def _to_float(value) -> float:
    try:
        f = float(value)
        return f if math.isfinite(f) else 0.0
    except (TypeError, ValueError):
        return 0.0


def require_tools() -> None:
    missing = [t for t in ("ffmpeg", "ffprobe") if shutil.which(t) is None]
    if missing:
        raise RenderError(
            "ffmpeg/ffprobe를 찾을 수 없습니다: " + ", ".join(missing) + "\n"
            "  · macOS: brew install ffmpeg\n"
            "  · Windows: winget install Gyan.FFmpeg  (설치 후 터미널 재시작)\n"
            "  · Ubuntu/Debian: sudo apt install ffmpeg"
        )


def probe_media(path: Path) -> dict:
    """영상·오디오 스트림 정보를 ffprobe(JSON)로 읽는다."""
    res = run(
        [
            "ffprobe", "-v", "error", "-print_format", "json",
            "-show_format", "-show_streams", str(path),
        ]
    )
    if res.returncode != 0:
        raise RenderError(f"ffprobe 실패: {path}\n{res.stderr.strip()}")
    info = json.loads(res.stdout or "{}")
    streams = info.get("streams", [])
    v = next((s for s in streams if s.get("codec_type") == "video"), None)
    a = next((s for s in streams if s.get("codec_type") == "audio"), None)
    if v is None:
        raise RenderError(f"영상 스트림이 없습니다: {path}")
    fmt_dur = _to_float(info.get("format", {}).get("duration"))
    vdur = _to_float(v.get("duration")) or fmt_dur
    adur = _to_float(a.get("duration")) if a else 0.0
    return {
        "path": path,
        "vcodec": v.get("codec_name"),
        "width": int(v.get("width") or 0),
        "height": int(v.get("height") or 0),
        "pix_fmt": v.get("pix_fmt"),
        "vfps": v.get("avg_frame_rate") or v.get("r_frame_rate") or "",
        "vdur": vdur,
        "adur": adur,
        "has_audio": a is not None,
        "size": int(info.get("format", {}).get("size") or path.stat().st_size),
    }


def _fmt_fps(value: str) -> str:
    if not value:
        return "?"
    try:
        num, den = value.split("/")
        return f"{float(num) / float(den):.3f}fps"
    except (ValueError, ZeroDivisionError):
        return value


def resolve_input_dir(arg: str | None) -> Path:
    """--input-dir이 없으면 input/ep01 → (없으면) assets/ep01 순으로 찾는다."""
    if arg:
        p = Path(arg).expanduser()
        return p if p.is_absolute() else (Path.cwd() / p)
    for rel in ("input/ep01", "assets/ep01"):
        cand = REPO_ROOT / rel
        if cand.is_dir():
            return cand
    return REPO_ROOT / "input/ep01"


def detect_korean_font(preferred: str | None) -> tuple[str, str]:
    """PC에 설치된 한국어 폰트를 찾는다. 못 찾으면 기본값을 돌려주고 경고한다."""
    if preferred:
        return preferred, "직접 지정(--font)"

    families: list[str] = []
    if shutil.which("fc-list"):
        out = run(["fc-list", ":lang=ko", "family"]).stdout or ""
        for line in out.splitlines():
            for fam in line.split(","):
                fam = fam.strip().replace("\\-", "-")
                if fam and fam not in families:
                    families.append(fam)

    lookup = {f.lower(): f for f in families}
    for cand in PREFERRED_FONTS:
        if cand.lower() in lookup:
            return lookup[cand.lower()], "fc-list :lang=ko"

    # fc-list는 없지만 fc-match가 있으면 후보별로 질의
    if shutil.which("fc-match"):
        for cand in PREFERRED_FONTS:
            res = run(["fc-match", "-f", "%{family}", f":lang=ko:family={cand}"])
            fam = (res.stdout or "").split(",")[0].strip()
            if fam and fam.lower() == cand.lower():
                return fam, "fc-match"

    if families:
        return families[0], "fc-list :lang=ko (첫 번째 한국어 폰트)"

    return PREFERRED_FONTS[0], "fallback(한국어 폰트를 감지하지 못함 — 설치 후 재렌더 권장)"


def load_sfx_cues(sfx_dir: Path) -> tuple[list[dict], str]:
    """--sfx-dir에서 효과음 큐를 읽는다.

    1순위: cues.json — [{"file": "00.05_finger-tap.wav", "at": 0.05, "gain_db": -6}, ...]
    2순위: 파일명 앞 타임스탬프 — 예) 00.05_finger-tap.wav, 7.2_seaweed-rustle.wav
           (시간 단위는 최종 타임라인 기준 '초', 기본 게인 -6dB)
    """
    if not sfx_dir.is_dir():
        raise RenderError(f"--sfx-dir 폴더가 없습니다: {sfx_dir}")

    manifest = sfx_dir / "cues.json"
    if manifest.exists():
        try:
            data = json.loads(manifest.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            raise RenderError(f"cues.json을 읽지 못했습니다: {exc}") from exc
        cues = []
        for item in data:
            f = (sfx_dir / str(item["file"])).resolve()
            if not f.is_file():
                raise RenderError(f"cues.json에 적힌 효과음 파일이 없습니다: {f}")
            cues.append({"file": f, "at": float(item["at"]), "gain_db": float(item.get("gain_db", -6.0))})
        cues.sort(key=lambda c: c["at"])
        return cues, "cues.json"

    cues = []
    for p in sorted(sfx_dir.iterdir()):
        if not p.is_file() or p.suffix.lower() not in AUDIO_EXTS:
            continue
        m = re.match(r"^(\d+(?:\.\d+)?)\s*s?(?:[_-].*)?$", p.stem)
        if not m:
            print(f"  · 파일명에서 시각을 읽지 못해 제외: {p.name}  (예: 00.05_finger-tap.wav)")
            continue
        cues.append({"file": p.resolve(), "at": float(m.group(1)), "gain_db": -6.0})
    cues.sort(key=lambda c: c["at"])
    return cues, "파일명 앞 타임스탬프"


def _filter_path(path: Path) -> str:
    """ffmpeg filter 인자 안에서 안전하도록 경로 특수문자를 이스케이프."""
    s = str(path)
    for ch in ("\\", ":", "'", "[", "]", ",", ";"):
        s = s.replace(ch, "\\" + ch)
    return s


SUBS_FONT_SIZE = 58
SUBS_OUTLINE = 3
SUBS_MARGIN_V = 260   # 화면 하단 250px 안전 영역 안쪽
SUBS_MARGIN_LR = 60


def _ass_time(t: str) -> str:
    """SRT '00:00:00,300' → ASS '0:00:00.30'."""
    m = re.match(r"^\s*(\d+):(\d+):(\d+)[,.](\d+)\s*$", t)
    if not m:
        raise RenderError(f"자막 시간 형식을 읽지 못했습니다: {t!r} (예: 00:00:00,300)")
    h, mi, s, frac = m.groups()
    cs = int((frac + "00")[:2])
    return f"{int(h)}:{mi}:{s}.{cs:02d}"


def srt_to_ass(srt_path: Path, out_ass: Path, font: str) -> None:
    """SRT를 1080×1920 기준 ASS로 변환한다.

    libass는 SRT를 384×288 기준으로 해석해 폰트·여백이 크게 어긋날 수 있어,
    PlayResX/Y=1080×1920과 스타일을 명시한 ASS를 직접 만든다.
    """
    try:
        raw = srt_path.read_text(encoding="utf-8-sig")
    except UnicodeDecodeError:
        raw = srt_path.read_text(encoding="cp949", errors="replace")
    raw = raw.replace("\r\n", "\n").replace("\r", "\n")
    blocks = re.split(r"\n\s*\n", raw.strip())
    events: list[str] = []
    for block in blocks:
        lines = [ln.strip("\ufeff") for ln in block.split("\n") if ln.strip()]
        if not lines:
            continue
        t_idx = next((i for i, ln in enumerate(lines) if "-->" in ln), None)
        if t_idx is None:
            continue
        start, end = [x.strip() for x in lines[t_idx].split("-->", 1)]
        text = "\\N".join(lines[t_idx + 1:])
        if not text:
            continue
        text = text.replace("{", "(").replace("}", ")")
        events.append(f"Dialogue: 0,{_ass_time(start)},{_ass_time(end)},Default,,0,0,0,,{text}")
    if not events:
        raise RenderError(f"자막 파일에서 자막을 찾지 못했습니다: {srt_path}")

    style = (
        f"Style: Default,{font},{SUBS_FONT_SIZE},"
        "&H00FFFFFF,&H000000FF,&H00000000,&H66000000,"
        f"0,0,0,0,100,100,0,0,1,{SUBS_OUTLINE},0,2,"
        f"{SUBS_MARGIN_LR},{SUBS_MARGIN_LR},{SUBS_MARGIN_V},1"
    )
    content = "\n".join([
        "[Script Info]",
        "ScriptType: v4.00+",
        f"PlayResX: {WIDTH}",
        f"PlayResY: {HEIGHT}",
        "WrapStyle: 0",
        "ScaledBorderAndShadow: yes",
        "",
        "[V4+ Styles]",
        "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour,"
        " Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline,"
        " Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
        style,
        "",
        "[Events]",
        "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text",
        *events,
        "",
    ])
    out_ass.write_text(content, encoding="utf-8")


def build_plan(args, input_dir: Path, output: Path) -> dict:
    cuts = []
    for name in CUT_NAMES:
        p = input_dir / f"{name}.mp4"
        if not p.is_file():
            found = sorted(x.name for x in input_dir.glob("*")) if input_dir.is_dir() else []
            raise RenderError(
                f"입력 파일이 없습니다: {p}\n"
                f"  · --input-dir 폴더: {input_dir}\n"
                f"  · 폴더 안 파일: {', '.join(found) if found else '(비어 있음 또는 폴더 없음)'}"
            )
        info = probe_media(p)
        if not info["has_audio"]:
            raise RenderError(f"오디오 스트림이 없습니다: {p} (컷별 원본 오디오가 있어야 믹스할 수 있습니다)")
        cuts.append(info)

    # 컷별 정규화 길이: 영상·오디오 중 짧은 쪽을 30fps 프레임 경계로 내림 (5.0167 → 5.0)
    durations = []
    for info, name in zip(cuts, CUT_NAMES):
        shortest = min(info["vdur"], info["adur"]) if info["adur"] else info["vdur"]
        d = math.floor(shortest * FPS + 1e-6) / FPS
        if d < 1.0:
            raise RenderError(f"{name}.mp4 길이가 너무 짧습니다: {shortest:.3f}s")
        durations.append(d)

    if args.trim_tail > 0:
        if durations[-1] - args.trim_tail < 1.0:
            raise RenderError("--trim-tail 값이 너무 큽니다 (마지막 컷이 1초 미만으로 남습니다).")
        durations[-1] = round(durations[-1] - args.trim_tail, 4)

    # xfade/acrossfade 타임라인
    offsets = []
    elapsed = durations[0]
    for i in range(1, len(durations)):
        off = round(elapsed - XFADE, 4)
        offsets.append(off)
        elapsed = round(elapsed + durations[i] - XFADE, 4)
    total = round(elapsed, 4)
    if args.loop_tail:
        total = round(total - XFADE, 4)

    # 자막
    subs: Path | None = None
    font = ""
    font_src = ""
    if not args.no_subtitles:
        cand = Path(args.subtitles).expanduser()
        if not cand.is_absolute():
            cand = Path.cwd() / cand
        if cand.is_file():
            subs = cand
            font, font_src = detect_korean_font(args.font)
        else:
            print(f"안내: 자막 파일이 없어 번인을 건너뜁니다 — {cand}")

    # 효과음
    cues: list[dict] = []
    cue_src = ""
    if args.sfx_dir:
        cand = Path(args.sfx_dir).expanduser()
        if not cand.is_absolute():
            cand = Path.cwd() / cand
        cues, cue_src = load_sfx_cues(cand)
        late = [c for c in cues if c["at"] >= total]
        if late:
            names = ", ".join(c["file"].name for c in late)
            print(f"경고: 최종 길이({total:.2f}s) 밖에 있는 효과음 큐는 재생되지 않습니다: {names}")

    return {
        "input_dir": input_dir,
        "output": output,
        "cuts": cuts,
        "durations": durations,
        "offsets": offsets,
        "total": total,
        "subs": subs,
        "font": font,
        "font_src": font_src,
        "cues": cues,
        "cue_src": cue_src,
    }


def print_plan(plan: dict, args) -> None:
    print("=" * 68)
    print("ep01 최종 렌더링 계획")
    print("=" * 68)
    print(f"입력 폴더 : {plan['input_dir']}")
    print(f"출력 파일 : {plan['output']}")
    print("-" * 68)
    for i, (info, d) in enumerate(zip(plan["cuts"], plan["durations"])):
        start = 0.0 if i == 0 else plan["offsets"][i - 1]
        end = start + d
        print(
            f"  cut{i + 1:02d}  {info['path'].name:<10} "
            f"{info['width']}x{info['height']} {_fmt_fps(info['vfps'])} "
            f"{info['vdur']:.3f}s → 정규화 {d:.3f}s  (타임라인 {start:.2f}~{end:.2f}s)"
        )
    print("-" * 68)
    print(f"전환         : 컷 사이 {XFADE:.1f}s 크로스디졸브(xfade) + audio acrossfade")
    if args.loop_tail:
        print(f"루프 테일    : 켬 — 마지막 {XFADE:.1f}s를 첫 {XFADE:.1f}s와 디졸브 (총 {plan['total']:.2f}s)")
    if args.trim_tail > 0:
        print(f"끝 트림      : 마지막 컷에서 {args.trim_tail:.2f}s 잘라냄")
    if plan["subs"]:
        print(f"자막 번인    : {plan['subs']}")
        print(f"자막 폰트    : {plan['font']}  ({plan['font_src']})")
    else:
        print("자막 번인    : 없음")
    if args.sfx_dir:
        if plan["cues"]:
            print(f"효과음 믹스  : {len(plan['cues'])}개 큐 ({plan['cue_src']})")
            for c in plan["cues"]:
                print(f"  · {c['at']:6.2f}s  {c['gain_db']:+5.1f}dB  {c['file'].name}")
        else:
            print("효과음 믹스  : --sfx-dir 폴더에 큐가 없어 원본 오디오만 사용")
    print(f"오디오 정규화: loudnorm I={LOUDNORM_TARGET:.0f} LUFS / TP={LOUDNORM_TP} dBTP / LRA={LOUDNORM_LRA}"
          " → 측정·보정 후 AAC 192k 48kHz 스테레오")
    print(f"영상 인코딩  : libx264 preset={args.preset} crf={args.crf} High, yuv420p, 30fps CFR, {WIDTH}x{HEIGHT}")
    print(f"예상 길이    : {plan['total']:.2f}s")
    print("-" * 68)
    if not args.sfx_dir:
        print("효과음 배치 참고 타임코드 (자세한 내용은 drafts/ep01-edit-guide.md):")
        for at, desc in SFX_PLAN:
            print(f"  · {at:5.2f}s  {desc}")
        print("-" * 68)


def build_normalize_cmd(info: dict, d: float, out_path: Path) -> list[str]:
    """1단계: 컷 하나를 1080x1920·30fps CFR·yuv420p 중간 파일로 정규화."""
    vf = (
        f"scale={WIDTH}:{HEIGHT}:flags=lanczos:force_original_aspect_ratio=increase,"
        f"crop={WIDTH}:{HEIGHT},{UNSHARP},fps={FPS},format=yuv420p,setsar=1,"
        f"trim=duration={d:.4f},setpts=PTS-STARTPTS"
    )
    af = (
        "aresample=48000,"
        "aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,"
        f"atrim=duration={d:.4f},asetpts=PTS-STARTPTS"
    )
    return [
        "ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-nostats",
        "-i", str(info["path"]),
        "-vf", vf, "-af", af,
        # 중간 파일은 화질 손실을 최소화한 고화질(CRF 14, fast)로 저장하고 최종 인코딩은 조립 단계에서 1회만 한다.
        "-c:v", "libx264", "-preset", "fast", "-crf", "14",
        "-profile:v", "high", "-pix_fmt", "yuv420p",
        "-r", str(FPS), "-fps_mode", "cfr",
        "-c:a", "pcm_s16le", "-ar", "48000", "-ac", "2",
        "-t", f"{d:.4f}",
        str(out_path),
    ]


def build_audio_graph(plan: dict, args, norm_paths: list[Path]) -> tuple[list[str], list[Path], str]:
    """2단계: 정규화된 컷 오디오를 acrossfade로 잇고 효과음·루프 테일을 적용한다(음량 보정 전)."""
    filters: list[str] = []
    inputs: list[Path] = list(norm_paths)
    acur = "0:a"

    for i in range(1, len(norm_paths)):
        filters.append(f"[{acur}][{i}:a]acrossfade=d={XFADE}:c1=tri:c2=tri[ax{i}]")
        acur = f"ax{i}"

    if plan["cues"]:
        filters.append(
            f"[{acur}]aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo[abase]"
        )
        acur = "abase"
        labels = []
        for k, cue in enumerate(plan["cues"]):
            idx = len(norm_paths) + k
            inputs.append(cue["file"])
            ms = max(0, int(round(cue["at"] * 1000)))
            filters.append(
                f"[{idx}:a]aresample=48000,"
                "aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,"
                f"volume={cue['gain_db']:.1f}dB,adelay={ms}|{ms}[sfx{k}]"
            )
            labels.append(f"[sfx{k}]")
        filters.append(
            f"[{acur}]{''.join(labels)}amix=inputs={1 + len(labels)}:duration=first:"
            "dropout_transition=0:normalize=0[acuts]"
        )
        acur = "acuts"

    # 루프 테일: 마지막 0.2초를 첫 0.2초와 디졸브하고 앞 0.2초는 잘라내 무한 루프에 맞춘다
    if args.loop_tail:
        filters.append(f"[{acur}]asplit[amain][ahead]")
        filters.append(f"[amain]atrim=start={XFADE},asetpts=PTS-STARTPTS[am]")
        filters.append(f"[ahead]atrim=start=0:end={XFADE},asetpts=PTS-STARTPTS[ah]")
        filters.append(f"[am][ah]acrossfade=d={XFADE}:c1=tri:c2=tri[aloop]")
        acur = "aloop"

    filters.append(
        f"[{acur}]aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo[apre]"
    )
    return filters, inputs, "apre"


def measure_loudness(path: Path) -> dict:
    """ffmpeg loudnorm(측정 모드)으로 통합 음량(LUFS)과 True Peak(dBTP)를 읽는다."""
    res = subprocess.run(
        [
            "ffmpeg", "-hide_banner", "-nostats", "-i", str(path), "-vn",
            "-af", f"loudnorm=I={LOUDNORM_TARGET:.0f}:TP={LOUDNORM_TP}:LRA={LOUDNORM_LRA}:print_format=json",
            "-f", "null", "-",
        ],
        stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
    )
    txt = res.stderr or ""
    m = re.search(r"\{[^{}]*\"input_i\"[^{}]*\}", txt, re.S)
    out = {"input_i": None, "input_tp": None, "input_lra": None}
    if not m:
        return out
    try:
        d = json.loads(m.group(0))
    except json.JSONDecodeError:
        return out

    def num(v):
        try:
            return float(v)
        except (TypeError, ValueError):
            return None

    out["input_i"] = num(d.get("input_i"))
    out["input_tp"] = num(d.get("input_tp"))
    out["input_lra"] = num(d.get("input_lra"))
    return out


def normalize_audio(premaster: Path, out_wav: Path, total: float) -> dict:
    """loudnorm 단일 패스는 조용한 원본에서 -14 LUFS보다 낮게 나오므로,
    측정→목표(I) 보정을 반복해 실제 통합 음량을 -14 LUFS ±0.4 안에 맞춘다.
    (필터는 loudnorm=I=…:TP=-2.0:LRA=11 — AAC 인코딩 피크 여유분 — 그대로 사용)"""
    target = LOUDNORM_TARGET
    stats = {"input_i": None, "input_tp": None, "input_lra": None}
    for _ in range(4):
        flt = f"loudnorm=I={target:.2f}:TP={LOUDNORM_TP}:LRA={LOUDNORM_LRA}"
        res = subprocess.run(
            [
                "ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-nostats",
                "-i", str(premaster), "-af", flt,
                "-ar", "48000", "-ac", "2", "-c:a", "pcm_f32le",
                "-t", f"{total:.3f}", str(out_wav),
            ],
            stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
        )
        if res.returncode != 0:
            tail = "\n".join((res.stderr or "").strip().splitlines()[-15:])
            raise RenderError(f"loudnorm 오디오 정규화 실패 (exit {res.returncode}):\n{tail}")
        stats = measure_loudness(out_wav)
        i = stats["input_i"]
        if i is None or not math.isfinite(i):
            break
        if abs(i - LOUDNORM_TARGET) <= 0.4:
            break
        target = max(-60.0, min(0.0, round(target + (LOUDNORM_TARGET - i), 2)))
    stats["loudnorm_target_i"] = target
    return stats


def build_visual_graph(plan: dict, args, subs_tmp: Path | None) -> tuple[list[str], str]:
    """3단계: 정규화된 컷 영상에 xfade → (선택) 루프 테일 → (선택) 자막 번인."""
    filters: list[str] = []
    vcur = "0:v"

    for i in range(1, len(plan["durations"])):
        off = plan["offsets"][i - 1]
        filters.append(
            f"[{vcur}][{i}:v]xfade=transition=fade:duration={XFADE}:offset={off:.4f}[vx{i}]"
        )
        vcur = f"vx{i}"

    # 루프 테일: 마지막 0.2초를 첫 0.2초와 디졸브하고 앞 0.2초는 잘라낸다 → 끝 프레임이 첫 프레임과 이어짐
    if args.loop_tail:
        base_total = round(plan["total"] + XFADE, 4)
        loop_off = round(base_total - 2 * XFADE, 4)
        filters.append(f"[{vcur}]split[vmain][vhead]")
        filters.append(f"[vmain]trim=start={XFADE},setpts=PTS-STARTPTS[vm]")
        filters.append(f"[vhead]trim=start=0:end={XFADE},setpts=PTS-STARTPTS[vh]")
        filters.append(
            f"[vm][vh]xfade=transition=fade:duration={XFADE}:offset={loop_off:.4f}[vloop]"
        )
        vcur = "vloop"

    if subs_tmp is not None:
        # ASS 자막(1080x1920 PlayRes, 하단 안전 영역 스타일)을 영상에 번인
        filters.append(f"[{vcur}]ass=filename='{_filter_path(subs_tmp)}'[vsub]")
        vcur = "vsub"

    filters.append(f"[{vcur}]null[vout]")
    return filters, "vout"


def verify_output(path: Path, expected_total: float) -> dict:
    res = run(
        [
            "ffprobe", "-v", "error", "-select_streams", "v:0",
            "-show_entries", "stream=codec_name,width,height,r_frame_rate,avg_frame_rate,pix_fmt,nb_frames",
            "-of", "json", str(path),
        ]
    )
    v = (json.loads(res.stdout or "{}").get("streams") or [{}])[0]
    res_a = run(
        [
            "ffprobe", "-v", "error", "-select_streams", "a:0",
            "-show_entries", "stream=codec_name,sample_rate,channels,bit_rate",
            "-of", "json", str(path),
        ]
    )
    a = (json.loads(res_a.stdout or "{}").get("streams") or [{}])[0]
    res_f = run(
        [
            "ffprobe", "-v", "error",
            "-show_entries", "format=duration,size,bit_rate",
            "-of", "json", str(path),
        ]
    )
    fmt = json.loads(res_f.stdout or "{}").get("format", {})
    loud = measure_loudness(path)
    li, ltp = loud.get("input_i"), loud.get("input_tp")

    checks = {
        "해상도 1080x1920": int(v.get("width") or 0) == WIDTH and int(v.get("height") or 0) == HEIGHT,
        "30fps CFR": v.get("r_frame_rate") == f"{FPS}/1" and v.get("avg_frame_rate") == f"{FPS}/1",
        "H.264 / yuv420p": v.get("codec_name") == "h264" and v.get("pix_fmt") == "yuv420p",
        "AAC 오디오": a.get("codec_name") == "aac",
        "길이 15~60초": 15.0 <= _to_float(fmt.get("duration")) <= 60.0,
        "길이 목표 일치(±0.25s)": abs(_to_float(fmt.get("duration")) - expected_total) <= 0.25,
        "음량 -14 LUFS 내외(±1.0)": li is not None and math.isfinite(li) and abs(li - LOUDNORM_TARGET) <= 1.0,
        "True Peak -1 dBTP 이하": ltp is not None and math.isfinite(ltp) and ltp <= -1.0,
    }
    return {
        "width": v.get("width"),
        "height": v.get("height"),
        "fps": v.get("avg_frame_rate"),
        "frames": v.get("nb_frames"),
        "vcodec": v.get("codec_name"),
        "pix_fmt": v.get("pix_fmt"),
        "acodec": a.get("codec_name"),
        "sample_rate": a.get("sample_rate"),
        "channels": a.get("channels"),
        "duration": _to_float(fmt.get("duration")),
        "size": int(fmt.get("size") or 0),
        "bit_rate": int(_to_float(fmt.get("bit_rate"))),
        "loudness_i": li,
        "loudness_tp": ltp,
        "checks": checks,
    }


def parse_args(argv: list[str]) -> argparse.Namespace:
    p = argparse.ArgumentParser(
        description="ep01 최종 렌더링 — 4컷 1080x1920 30fps H.264/AAC · 0.2s 크로스디졸브 · 자막/효과음 선택",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    p.add_argument("--input-dir", default=None,
                   help="cut01.mp4~cut04.mp4가 있는 폴더 (미지정 시 input/ep01 → assets/ep01 자동 탐색)")
    p.add_argument("--output", default=None,
                   help=f"출력 파일 경로 (기본: {DEFAULT_OUTPUT})")
    p.add_argument("--subtitles", default=None,
                   help=f"번인할 SRT 자막 경로 (기본: {DEFAULT_SUBS}, 파일이 있을 때만 번인)")
    p.add_argument("--no-subtitles", action="store_true", help="자막 번인 끄기")
    p.add_argument("--font", default=None, help="자막 폰트 패밀리 직접 지정 (예: 'Noto Sans KR')")
    p.add_argument("--sfx-dir", default=None,
                   help="효과음 큐 폴더 (cues.json 또는 '00.05_파일명.wav' 형식)")
    p.add_argument("--loop-tail", action="store_true",
                   help="마지막→첫 프레임 0.2초 디졸브로 무한 루프 연결 추가")
    p.add_argument("--trim-tail", type=float, default=0.0,
                   help="마지막 컷 끝을 N초 잘라낸 뒤 전환 (손끝이 너무 커질 때 0.3 권장)")
    p.add_argument("--crf", type=int, default=18, help="libx264 CRF (낮을수록 고화질)")
    p.add_argument("--preset", default="medium", help="libx264 preset")
    p.add_argument("--dry-run", action="store_true", help="인코딩 없이 계획만 출력")
    return p.parse_args(argv)


def main(argv: list[str]) -> int:
    args = parse_args(argv)
    try:
        require_tools()
        input_dir = resolve_input_dir(args.input_dir)
        if args.output:
            output = Path(args.output).expanduser()
            if not output.is_absolute():
                output = Path.cwd() / output
        else:
            output = REPO_ROOT / DEFAULT_OUTPUT
        if args.no_subtitles and args.subtitles:
            print("안내: --no-subtitles가 있어 --subtitles는 무시합니다.")
        if not args.subtitles:
            args.subtitles = str(REPO_ROOT / DEFAULT_SUBS)

        plan = build_plan(args, input_dir, output)
        print_plan(plan, args)

        if plan["total"] < 15.0 or plan["total"] > 60.0:
            raise RenderError(
                f"최종 길이 {plan['total']:.2f}s가 쇼츠 규격(15~60초) 밖입니다. "
                "컷 길이/--trim-tail/--loop-tail을 확인하세요."
            )

        if args.dry_run:
            print("dry-run: 인코딩하지 않고 종료합니다.")
            return 0

        output.parent.mkdir(parents=True, exist_ok=True)

        with tempfile.TemporaryDirectory(prefix="ep01_render_") as tmp:
            tmpdir = Path(tmp)

            # 1단계: 컷별 정규화 (1080x1920 lanczos + unsharp, 30fps CFR, yuv420p, 48kHz 스테레오)
            norm_paths: list[Path] = []
            for i, (info, d) in enumerate(zip(plan["cuts"], plan["durations"])):
                name = CUT_NAMES[i]
                norm_out = tmpdir / f"{name}-1080p.mov"
                print(f"[1/3] {name} 정규화 중… {info['width']}x{info['height']} → {WIDTH}x{HEIGHT}, {d:.2f}s")
                res = subprocess.run(
                    build_normalize_cmd(info, d, norm_out),
                    stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
                )
                if res.returncode != 0 or not norm_out.is_file():
                    tail = "\n".join((res.stderr or "").strip().splitlines()[-15:])
                    raise RenderError(f"{name} 정규화 실패 (exit {res.returncode}):\n{tail}")
                norm_paths.append(norm_out)

            # 2단계: 오디오 조립(acrossfade + 효과음 + 루프 테일) → loudnorm 측정·보정
            print("[2/3] 오디오 믹스·음량 정규화 중…")
            audio_filters, audio_inputs, apre = build_audio_graph(plan, args, norm_paths)
            premaster = tmpdir / "premaster.wav"
            loud_wav = tmpdir / "premaster-loudnorm.wav"
            cmd_a: list[str] = ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-nostats"]
            for inp in audio_inputs:
                cmd_a += ["-i", str(inp)]
            cmd_a += [
                "-filter_complex", ";".join(audio_filters),
                "-map", f"[{apre}]",
                "-ar", "48000", "-ac", "2", "-c:a", "pcm_f32le",
                "-t", f"{plan['total']:.3f}",
                str(premaster),
            ]
            res = subprocess.run(cmd_a, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
            if res.returncode != 0 or not premaster.is_file():
                tail = "\n".join((res.stderr or "").strip().splitlines()[-20:])
                raise RenderError(f"오디오 믹스 실패 (exit {res.returncode}):\n{tail}")
            loud_stats = normalize_audio(premaster, loud_wav, plan["total"])
            li, ltp = loud_stats.get("input_i"), loud_stats.get("input_tp")

            subs_tmp: Path | None = None
            if plan["subs"] is not None:
                # 경로 특수문자 문제를 피하려고 임시 폴더에 단순한 이름으로 변환·복사
                if plan["subs"].suffix.lower() == ".ass":
                    subs_tmp = tmpdir / "ep01-subtitles.ass"
                    shutil.copyfile(plan["subs"], subs_tmp)
                else:
                    subs_tmp = tmpdir / "ep01-subtitles.ass"
                    srt_to_ass(plan["subs"], subs_tmp, plan["font"])

            # 3단계: 영상 조립(xfade + 루프 테일 + 자막) + 최종 인코딩(정규화된 오디오 합치기)
            print("[3/3] 크로스디졸브 조립·최종 인코딩 시작…")
            vfilters, vout = build_visual_graph(plan, args, subs_tmp)
            cmd_v: list[str] = ["ffmpeg", "-y", "-hide_banner", "-loglevel", "warning", "-nostats"]
            for inp in norm_paths:
                cmd_v += ["-i", str(inp)]
            audio_idx = len(norm_paths)
            cmd_v += ["-i", str(loud_wav)]
            cmd_v += [
                "-filter_complex", ";".join(vfilters),
                "-map", f"[{vout}]", "-map", f"{audio_idx}:a",
                "-c:v", "libx264", "-preset", args.preset, "-crf", str(args.crf),
                "-profile:v", "high", "-level", "4.2", "-pix_fmt", "yuv420p",
                "-r", str(FPS), "-fps_mode", "cfr",
                "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
                "-t", f"{plan['total']:.3f}",
                "-movflags", "+faststart",
                str(output),
            ]
            res = subprocess.run(cmd_v, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
            if res.returncode != 0:
                tail = "\n".join((res.stderr or "").strip().splitlines()[-25:])
                raise RenderError(f"ffmpeg 최종 인코딩 실패 (exit {res.returncode}):\n{tail}")
            if (res.stderr or "").strip():
                noise = [
                    ln for ln in res.stderr.strip().splitlines()
                    if ln.strip() and "Guessed Channel Layout" not in ln
                ]
                if noise:
                    print("ffmpeg 경고/로그:")
                    print("  " + "\n  ".join(noise[-10:]))

        result = verify_output(output, plan["total"])
        print("=" * 68)
        print("렌더링 완료")
        print("=" * 68)
        print(f"출력 경로 : {output}")
        print(
            f"영상      : {result['vcodec']} {result['width']}x{result['height']} "
            f"{result['pix_fmt']} {result['fps']} frames={result['frames']}"
        )
        print(
            f"오디오    : {result['acodec']} {result['sample_rate']}Hz {result['channels']}ch "
            f"/ {li:.1f} LUFS, TP {ltp:.2f} dBTP "
            f"(loudnorm target I={loud_stats.get('loudnorm_target_i')})"
            if li is not None and ltp is not None and math.isfinite(li) and math.isfinite(ltp)
            else f"오디오    : {result['acodec']} {result['sample_rate']}Hz {result['channels']}ch"
        )
        print(
            f"파일      : {result['duration']:.2f}s, {result['size'] / 1048576:.2f}MB, "
            f"{result['bit_rate'] / 1000:.0f}kbps"
        )
        failed = [k for k, ok in result["checks"].items() if not ok]
        for k, ok in result["checks"].items():
            print(f"  [{'PASS' if ok else 'FAIL'}] {k}")
        if failed:
            print("검증 실패 항목:", ", ".join(failed))
            return 1
        print("검증: 모두 PASS")
        return 0

    except RenderError as exc:
        print(f"오류: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
