# scripts/ — FFmpeg 렌더링·자막 스크립트

**Claude Code**가 로컬에서 실행하는 자동화 스크립트를 두는 폴더입니다.
`drafts/`의 대본·자막 타이밍과 `prompts/`의 컷 구성을 바탕으로, `assets/`(또는 `input/`)의
원본 클립을 1080×1920 세로형 쇼츠로 렌더링합니다.

## 현재 스크립트

| 파일 | 역할 |
| --- | --- |
| `render_ep01.py` | **ep01 최종 렌더러** — 컷 정규화(1080×1920, 30fps CFR) → 0.2s 크로스디졸브 → 선택 자막 번인·효과음 믹스·루프 테일 → loudnorm(-14 LUFS) → `+faststart` MP4 |
| `ep01-subtitles.srt` | ep01 자막 샘플 4줄 (최종 19.4초 타임라인 기준, 편집해서 그대로 사용) |
| `render_sua_ep03_fastcut.py` | **sua-ep03 22초 빠른 템포 프리뷰 렌더러** (PIL 오버레이) — cut02 삭제 · cut03 프리즈 스냅줌 · cut04/05 핵심 한국어 크림슨 카드 · cut06 1.35× 상반신 크롭 + Recap 카드 · 합성 SFX · 720×1280 · `-14 LUFS` → **21.50초** |
| `sua-ep03-subtitles.srt` | sua-ep03 21.5초 빠른 템포 한·영 병기 자막 10큐 (KR + 로마자 + EN) |

관련 문서: [`drafts/ep01-edit-guide.md`](../drafts/ep01-edit-guide.md) (편집·자막·SFX·루프 기준), [`drafts/sua-ep03-edit-guide.md`](../drafts/sua-ep03-edit-guide.md) (수아 3편 22초 빠른 템포·한영 자막·핵심 한국어·cut06 크롭·SFX 큐시트), [`CLAUDE.md`](../CLAUDE.md) (규격·정책).

## 디렉토리 구조 (로컬 전용 파일은 커밋 금지)

```text
broto-ai-shorts/
├── assets/ep01/                 # [gitignored] 원본 클립·스틸 (로컬 전용)
│   ├── cut01.mp4 … cut04.mp4    #   Dreamina 원본 (720×1280)
│   ├── cut01.png … cut04.png    #   대표 스틸 (1080×1920)
│   └── sfx/                     #   (선택) 효과음 큐 — 파일명 또는 cues.json
│       ├── 00.05_finger-tap.wav
│       └── cues.json
├── input/ep01/                  # [gitignored] --input-dir 기본값 (assets/ep01이 없을 때 탐색)
├── output/                      # [gitignored] 렌더 결과물
│   └── ep01-final-1080x1920.mp4
└── scripts/
    ├── render_ep01.py
    ├── ep01-subtitles.srt
    └── README.md
```

- `--input-dir`를 생략하면 `input/ep01` → 없으면 `assets/ep01` 순으로 찾습니다.
- 원본·결과물(`*.mp4`, `*.png`, `output/`, `input/`)은 절대 커밋하지 않습니다. 테스트 렌더는 저장소 밖 경로에 둡니다.

## 사용법 (Claude Code에서 복붙)

```bash
# 0) 사전 확인 — ffmpeg/ffprobe, 입력 파일, 타임라인 계획만 출력 (인코딩 안 함)
python3 scripts/render_ep01.py --input-dir assets/ep01 --dry-run

# 1) 기본 최종 렌더 — 1080×1920 · 30fps · 0.2s 크로스디졸브 · 자막 · -14 LUFS
python3 scripts/render_ep01.py --input-dir assets/ep01
#   → output/ep01-final-1080x1920.mp4

# 2) 자막 없이 (순수 ASMR 버전)
python3 scripts/render_ep01.py --input-dir assets/ep01 --no-subtitles

# 3) 자막 파일 직접 지정 + 폰트 직접 지정
python3 scripts/render_ep01.py --input-dir assets/ep01 \
  --subtitles scripts/ep01-subtitles.srt --font "Noto Sans KR"

# 4) 무한 루프용 테일 디졸브 + cut04 끝 0.3초 트림 (손끝 크기 보정)
python3 scripts/render_ep01.py --input-dir assets/ep01 --loop-tail --trim-tail 0.3

# 5) 효과음 레이어 믹스 (assets/ep01/sfx/)
python3 scripts/render_ep01.py --input-dir assets/ep01 --sfx-dir assets/ep01/sfx

# 6) 테스트 렌더는 저장소 밖에 (커밋되지 않게)
python3 scripts/render_ep01.py --input-dir /경로/ep01 \
  --output /tmp/ep01-review/ep01-final-test.mp4 --no-subtitles
```

### 주요 옵션

| 옵션 | 기본값 | 설명 |
| --- | --- | --- |
| `--input-dir DIR` | `input/ep01` → `assets/ep01` | `cut01.mp4`~`cut04.mp4`가 있는 폴더 |
| `--output PATH` | `output/ep01-final-1080x1920.mp4` | 최종 MP4 경로 |
| `--subtitles PATH` | `scripts/ep01-subtitles.srt` | SRT(또는 ASS) 자막. 파일이 있을 때만 번인. SRT는 1080×1920 ASS로 자동 변환 |
| `--no-subtitles` | off | 자막 번인 끄기 |
| `--font FAMILY` | 자동 감지 | 자막 폰트 직접 지정. 미지정 시 Pretendard → Noto Sans KR → Noto Sans CJK KR → NanumGothic → Apple SD Gothic Neo → Malgun Gothic 순으로 `fc-list :lang=ko`에서 탐색 |
| `--sfx-dir DIR` | 없음 | 효과음 큐 폴더. `cues.json` 또는 `00.05_이름.wav` 파일명 타임스탬프 |
| `--loop-tail` | off | 마지막 0.2s → 첫 0.2s 디졸브(앞 0.2s 제거)로 무한 루프 연결 (총 -0.2s) |
| `--trim-tail SEC` | 0 | 마지막 컷 끝을 SEC초 덜어낸 뒤 전환 (cut04 손끝이 커질 때 0.3) |
| `--crf N` / `--preset P` | 18 / medium | libx264 최종 인코딩 품질 |
| `--dry-run` | off | 계획·타임코드만 출력하고 종료 |

### 렌더 단계 (스크립트가 하는 일)

1. **컷 정규화** — `cut01`~`cut04`를 하나씩 `scale=1080:1920:flags=lanczos:force_original_aspect_ratio=increase,crop=1080:1920,unsharp=3:3:0.5:3:3:0.0,fps=30,format=yuv420p,setsar=1`로 통일하고, 컷 길이를 30fps 프레임 경계(5.000s)로 고정해 임시 `libx264 -crf 14 -preset fast` MOV로 저장.
2. **오디오** — 컷별 0.2s `acrossfade` → (선택) 효과음 `adelay`+`amix` → (선택) 루프 테일 acrossfade → `loudnorm(I=-14, TP=-2.0, LRA=11)`을 측정→목표 보정 루프로 적용해 실제 통합 음량 **-14 LUFS 내외**, 최종 True Peak **-1 dBTP 이하**.
3. **영상 조립** — 0.2s `xfade` 크로스디졸브 → (선택) 루프 테일 xfade → (선택) ASS 자막 번인 → `libx264 -crf 18 -preset medium -profile:v high -pix_fmt yuv420p -r 30`, AAC 192k 48kHz, `+faststart`.
4. **자동 검증** — 1080×1920 / 30fps CFR / H.264 yuv420p / AAC / 15~60초 / 길이 일치 / 음량 -14 LUFS 내외 / True Peak -1 dBTP 이하를 확인해 PASS·FAIL 출력. 하나라도 FAIL이면 종료 코드 1.

### 기대 결과 (ep01 원본 4컷 기준, 2026-12-30 테스트)

| 옵션 | 길이 | 프레임 | 크기 | 음량 |
| --- | --- | --- | --- | --- |
| 기본 (`--no-subtitles`) | 19.40s | 582 | 1080×1920, 18.0MB | -14.3 LUFS / TP -1.84 dBTP |
| `--subtitles … --loop-tail` | 19.20s | 576 | 1080×1920, 18.1MB | -14.3 LUFS / TP -1.85 dBTP |
| `--sfx-dir …` | 19.40s | 582 | 1080×1920, 18.0MB | -14.4 LUFS / TP -1.85 dBTP |

## 수아 EP03 22초 빠른 템포 프리뷰 (`render_sua_ep03_fastcut.py`)

지금 있는 5초 클립(`cut01~06.mp4`)만으로 **새 영상 재생성 없이** 21.50초 프리뷰를 만든다.
(Pillow 필요: `pip install pillow`)

```bash
# 0) 타임라인만 확인
python3 scripts/render_sua_ep03_fastcut.py --input-dir assets/sua-ep03 --dry-run

# 1) 720×1280 프리뷰 + 6프레임 확인 시트(3×2)
python3 scripts/render_sua_ep03_fastcut.py \
  --input-dir assets/sua-ep03 \
  --output output/sua-ep03-fastcut-v2.mp4 \
  --sheet output/fastcut_v2_sheet.png
```

| 컷 | 최종 구간(초) | 원본 | 비고 |
| --- | --- | --- | --- |
| cut01 | 0.00–3.40 | 0.00–3.40 | 훅: 카드 태그 → 삑! 빨간 X |
| cut02 | — | **미사용** | 0.2초 뒤 얼굴 드리프트 → 삭제 |
| cut03 | 3.40–8.00 | 0.25–4.45 | 0.4s 프리즈(0.25s 프레임) 스냅줌 1.00→1.10× + 4.2s 재생 + 화이트 플래시 0.14s |
| cut04 | 8.00–13.00 | 0.00–5.00 | HELP 버튼 → **잘못 찍었어요! (Jal-mot jji-geo-sseo-yo!)** |
| cut05 | 13.00–18.00 | 0.00–5.00 | 역무원 도움 → 초록 화살표 → **도와주세요! / 감사합니다!** (자막 상단) |
| cut06 | 18.00–21.50 | 1.50–5.00 | **1.35× 상반신 크롭**(crop 720×1280 @111,230) + Recap 카드 (하체 블러 가림) |

- **오버레이:** Pillow로 자막 PNG를 만들어 bbox 크기로 잘라 `overlay` — 일반 자막(KR 흰 볼드 + EN 골드), 핵심 한국어 크림슨 카드(KR 84px + 로마자 + EN), Recap 아이보리/크림슨 카드, 상단 `@suakoreahacks` 워터마크(cut01·cut03).
- **오디오:** 원본 오디오 -12dB 앰비언스 + 스크립트가 직접 합성하는 SFX(삑!·띵·뿌잉·띠딩·화음) → 선형 게인 + `alimiter`(0.78) 수렴으로 `-14 LUFS` / TP ≤ -1.5 dBTP.
- **자동 검증:** 21.500s · 720×1280 · H.264/AAC · ≤10MB · 음량·TP 경고. 실측(2026-12-31): 645프레임 · 5.51MB · -14.20 LUFS · TP -1.74 dBTP.
- 상세 스펙·한국어 병기 원칙·TTS 가이드·SFX 큐시트: [`drafts/sua-ep03-edit-guide.md`](../drafts/sua-ep03-edit-guide.md).

## 효과음 큐 형식 (`--sfx-dir`)

```text
assets/ep01/sfx/
├── 00.05_finger-tap.wav      # 파일명 앞 숫자 = 최종 타임라인 기준 초 (기본 게인 -6dB)
├── 7.20_seaweed-rustle.wav
└── cues.json                 # (선택) 큐별 게인 지정 — 파일명 규칙보다 우선
```

```json
[
  {"file": "00.05_finger-tap.wav", "at": 0.05, "gain_db": -6},
  {"file": "7.20_seaweed-rustle.wav", "at": 7.2, "gain_db": -8}
]
```

- 큐 타임코드는 **xfade 적용 최종 타임라인(기본 19.40초)** 기준입니다. 배치표는 `drafts/ep01-edit-guide.md` 5장 참고.
- 확장자: `.wav .mp3 .m4a .aac .ogg .flac`.

## 규칙

- 스크립트는 저장소 루트 기준 **상대 경로**만 씁니다(절대 경로·계정 정보·API 키 금지). 입력/출력은 인자로 받습니다.
- 결과물·원본·자동 생성 임시 파일은 커밋하지 않습니다(`output/`, `input/`, `*.mp4`, `*.png` 등은 `.gitignore`).
- 자막 번인에는 오픈 라이선스 한국어 폰트만 사용합니다(Pretendard / Noto Sans KR / Noto Sans CJK KR 등).
- `ffmpeg`/`ffprobe`가 없으면 설치 안내를 출력하고 종료합니다.
- 변경 후에는 `--dry-run`과 짧은 스모크 테스트를 먼저 돌리고, 결과를 PR 본문이나 보고에 수치로 남깁니다.
- 업로드 전 유튜브 정책 체크리스트(`CLAUDE.md` 5장, `drafts/ep01-edit-guide.md` 7장)를 확인합니다.
