# CLAUDE.md — Claude Code 작업 지시서

이 저장소(`broto-ai-shorts`)를 클론한 PC의 **Claude Code**가 읽고 바로 작업할 수 있도록 작성한 지시서입니다.
영상 편집·렌더링 스크립트를 만들거나 수정하기 전에 이 문서를 끝까지 확인하세요.

---

## 0. 이 프로젝트가 하는 일

- **(주)브로토 가상 조직 '브로토 AI 쇼츠팀'** 파일럿: 국내 바이럴 AI 쇼츠를 기획 → Dreamina 생성 → FFmpeg 자동 편집 → YouTube Shorts / Instagram Reels 업로드
- 역할: 김유철 대표님(총괄 PD·최종 승인), 임수민 매니저님(파일럿 협업·검토), 브로토/Pickle(기획·운영 팀장), ChatGPT(대사·아이디어), Dreamina(영상 생성), **Claude Code(로컬 자동화·편집)** — 바로 당신의 역할입니다.

## 1. 저장소 구조와 파일 규칙

```text
drafts/     ep01-제목.md      기획안·대본·자막 타이밍 (사람이 읽는 원본)
prompts/    ep01-cuts.md      Dreamina 컷별 프롬프트·컷 길이·모션 지시
scripts/    build_ep01.py 등  FFmpeg 렌더링·자막·믹스 스크립트 (당신이 작성)
assets/     ep01/cut01.mp4 …  [gitignored] Dreamina로 만든 원본 클립·이미지·BGM (로컬 전용)
outputs/    ep01.mp4          [gitignored] 렌더링 결과물 (로컬 전용)
market-research/              시장조사·정책 문서
```

- 작업 아이디 `ep01`, `ep02` … 는 `drafts/`, `prompts/`, `assets/`, `outputs/`, `scripts/`에서 **동일하게** 사용합니다.
- 컷 번호는 `cut01`, `cut02` … 두 자리로 맞춥니다.

## 2. 영상 규격 (반드시 준수)

| 항목 | 값 |
| --- | --- |
| 해상도 | **세로형 1080×1920 (9:16)** |
| 프레임레이트 | **30fps** (원본 클립이 24/25fps여도 30fps로 정규화) |
| 코덱 | **H.264 (libx264, yuv420p)** / **AAC** 오디오 (48kHz, 스테레오) |
| 길이 | **15~60초** (Shorts / Reels 겸용) |
| 파일 형식 | `.mp4`, `+faststart` |
| 오디오 | 말소리 기준 `-14 LUFS` 내외 (loudnorm), 피크 `-1 dBTP` 이하 |
| 자막 | 화면 하단 안전 영역(하단 250px 안쪽)에 번인, 모바일에서 읽기 쉬운 크기 |

적용 원칙:
- 9:16이 아닌 원본은 `scale=1080:1920:force_original_aspect_ratio=increase` + `crop=1080:1920` (또는 여백이 의도된 연출이면 `pad`)로 맞춥니다.
- 컷 전환은 `concat` 필터 또는 `xfade`(0.2~0.4초)를 사용하고, 전환 길이만큼 전체 길이에서 차감합니다.
- 결과물은 `outputs/<아이디>.mp4`로, 로컬에만 저장합니다.

## 3. 절대 규칙 — `assets/` 원본은 커밋하지 않는다

- `assets/`, `outputs/`, `*.mp4`, `*.mov`, `*.wav`, `*.mp3` 등 대용량 미디어는 `.gitignore`에 등록되어 있습니다. **예외로 추가하거나 `git add -f` 하지 마세요.**
- `git add` 전에는 항상 `git status`와 `git diff --cached --stat`으로 스테이징된 파일 크기를 확인합니다. 수 MB 이상의 미디어·바이너리는 커밋하지 않습니다.
- `.env`, 로컬 경로가 담긴 설정, API 키, 비밀번호, 연락처, 사업 서류·여권·계좌 정보 등은 어떤 파일에도 쓰지 않습니다.
- 대용량 원본은 대표님 PC 또는 별도 드라이브/클라우드에만 보관합니다.

## 4. 렌더링 스크립트 요구사항 (`scripts/`)

`prompts/<아이디>-cuts.md`의 컷별 프롬프트·컷 길이와 `drafts/<아이디>-제목.md`의 대본·자막 타이밍을 읽어, FFmpeg로 다음을 수행하는 스크립트를 `scripts/`에 구현합니다.

1. **컷 이어 붙이기** — `assets/<아이디>/cut01.mp4 …`를 `prompts/`의 컷 순서·길이에 맞춰 정규화(해상도·fps·SAR) 후 연결
2. **자막 번인** — `drafts/`의 자막 타이밍(SRT 또는 마크다운 표)에서 SRT/ASS를 생성해 `subtitles=` 필터로 번인 (한국어 폰트 지정, 예: `Noto Sans KR` 또는 `Pretendard`, 외부 폰트는 로컬 경로 인자로 받음)
3. **BGM 믹스** — `assets/<아이디>/bgm.*`가 있으면 보이스 대비 -18~-24dB로 더킹(`sidechaincompress` 또는 볼륨 지정), 없으면 생략 가능
4. **오디오 정규화** — `loudnorm=I=-14:TP=-1.5:LRA=11`
5. **최종 출력** — `outputs/<아이디>.mp4`, H.264/AAC, 1080×1920, 30fps, `+faststart`

구현 지침:
- 스크립트는 **인자로 아이디를 받는** 형태로 작성합니다 (예: `python3 scripts/build_ep01.py` 또는 `python3 scripts/render.py ep01`). 하드코딩된 절대 경로는 금지하고, 저장소 루트 기준 상대 경로를 사용합니다.
- `ffmpeg`가 없으면 친절한 설치 안내를 출력하고 종료합니다. `ffprobe`로 자동 생성한 SRT는 `outputs/` 또는 임시 폴더에 두고 **커밋하지 않습니다**.
- 렌더링 전에 입력 파일 누락, 길이 합(15~60초), 해상도·fps를 검증하고 결과를 요약 출력합니다.
- ffmpeg 필터 예시:

```bash
# 컷 정규화 예시 (1080x1920, 30fps, SAR 1:1)
ffmpeg -i assets/ep01/cut01.mp4 \
  -vf "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,fps=30,setsar=1" \
  -c:v libx264 -pix_fmt yuv420p -an outputs/_cut01.mp4

# 자막 번인 + 오디오 정규화 + faststart 예시
ffmpeg -i outputs/_joined.mp4 -vf "subtitles=outputs/ep01.srt:force_style='FontName=Noto Sans KR,FontSize=54,Outline=2,MarginV=220'" \
  -af "loudnorm=I=-14:TP=-1.5:LRA=11" \
  -c:v libx264 -crf 18 -preset medium -pix_fmt yuv420p -r 30 \
  -c:a aac -b:a 192k -ar 48000 -movflags +faststart outputs/ep01.mp4
```

## 5. 2026년 7월 유튜브 수익화 정책 체크리스트

업로드 전에 아래 항목을 점검하고, 결과를 렌더링 요약이나 PR 본문에 적어 주세요. 자세한 배경은 `market-research/2026-12-korean-ai-shorts.md` 참고.

**AI 라벨("AI 사용" 공개) 대상 여부**
- [ ] 실제 촬영물처럼 **착각할 수 있는 장면**이 포함되어 있는가 → 업로드 시 '변경된 콘텐츠 / AI 사용' 라벨 체크 필요
- [ ] **AI가 만든 음악이 메인**인가(BGM·보컬 포함) → 라벨 체크 필요
- [ ] 캐릭터·세계관처럼 명백히 AI/애니메이션풍 연출은 대상 여부를 한 번 더 확인 (라벨 체크 자체가 수익 불이익은 없음)

**수익 정지·제재 위험 (해당되면 기획을 멈추고 보고)**
- [ ] 커뮤니티 글·타인 영상을 그대로 불펌해 TTS로 읽는 형식인가
- [ ] 같은 템플릿·문구를 반복 양산하는 공장식 구성인가
- [ ] **의료·금융·법률** 조언을 AI 아바타가 전달하는 내용인가
- [ ] 연출된 동물 구조·구조 영상처럼 보이는가

**안전한 방식**
- [ ] 직접 만든 오리지널 캐릭터·세계관과 오리지널 대본인가
- [ ] 매 편 스토리가 달라지는가
- [ ] 저작권 있는 음원·이미지·폰트·영상을 무허가 사용하지 않았는가

## 6. 브랜치·PR로 협업하기 (브로토/Pickle과 함께)

- `main`은 항상 동작·승인 가능한 상태로 유지합니다. **`main`에 직접 푸시하지 말고** 작업 브랜치를 만드세요.
- 브랜치 이름: `feat/ep01-render`, `fix/ep01-subtitle-timing`, `docs/youtube-policy-check` 형식
- 커밋 메시지: 한글로 간결하게, 무엇을 왜 바꿨는지 (`feat: ep01 FFmpeg 렌더링 스크립트 추가`). 미디어 파일이 섞이지 않았는지 커밋 전 `git status` 확인.
- PR 본문에는 다음을 포함합니다.
  - 변경 요약, 관련 아이디(`ep01` 등)
  - 실행 방법(명령어)과 테스트 결과(출력 길이·해상도·fps 확인)
  - 정책 체크리스트 점검 결과(AI 라벨 대상 여부 포함)
- PR을 올리면 브로토(Pickle)가 이슈·PR로 리뷰하고, 최종 승인과 업로드 GO는 김유철 대표님이 합니다.
- `.github/workflows/` 파일은 이 저장소에서 만들지 않습니다.
- 렌더링 결과물(`outputs/`)과 원본(`assets/`)은 PR에 올리지 말고, 수치와 스크린샷 설명만 남깁니다.

## 7. 작업 시작 전 빠른 체크

1. `git pull` 후 최신 `main`에서 작업 브랜치 생성
2. `drafts/<아이디>-*.md`와 `prompts/<아이디>-cuts.md`가 있는지 확인
3. `assets/<아이디>/`의 컷 클립이 컷 수와 맞는지 확인 (`ffprobe`로 길이·해상도)
4. 스크립트 작성 → 렌더링 → 길이 15~60초·1080×1920·30fps·H.264/AAC 검증
5. 정책 체크리스트 점검 → PR 작성
