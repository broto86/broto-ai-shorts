# sua-ep03 — Dreamina 실전 복붙 프롬프트 세트 (수아 3편 · 지하철 개찰구 편)

- **편:** sua-ep03 — 지하철 개찰구 `삑!` 카드 오류 (`drafts/sua-ep03-subway-storyboard.md`)
- **포맷:** 수아(Sua) v2 시네마틱 — 영화식 멀티앵글 + 상황극 대화 + 프리즈/턴 전환 팁 (`drafts/sua-v2-cinematic-format.md`)
- **화면비:** 9:16 세로 (1080×1920) · **5초 × 6컷 = 30초 원본** (편집 32초)
- **제작 순서:** `Seedream 5.5 무제한(0크레딧) 키프레임 6컷 → 베스트 1장 채택 → 수아 레퍼런스 고정 → Seedance 2.6(720P · 5s) 영상 변환`
- **저장 경로:** `assets/sua-ep03/cut01.mp4` … `cut06.mp4` (로컬 전용 · gitignored — 커밋 금지)

> **복붙 방법:** 각 컷의 `Image Prompt (영문)`은 **공통 비주얼 앵커가 이미 맨 앞에 붙은 완전한 한 덩어리**다. 그대로 복사해 Dreamina AI 이미지 프롬프트에 넣는다. 영상 변환 시에는 같은 컷의 `Motion / Video Prompt (영문)`를 Video 프롬프트에 붙여넣는다.

---

## 0. 공통 설정

| 항목 | 값 |
| --- | --- |
| 이미지 모델 | **AI 이미지 → Seedream 5.5** · `9:16` · `1.5K` · `3개 이미지` · **`무제한` 토글 ON (0크레딧)** |
| 이미지 후보 | 프롬프트당 3장 → 컷별 **베스트 1장** 채택 (6컷 = 18장 중 선택) |
| 영상 모델 | **Dreamina Seedance 2.6** · `첫 번째 프레임` 모드 · `9:16` · `720P` · `5s` · 프리셋 없음 |
| 영상 비용 | 컷당 145크레딧(정상가 185) × 6컷 = **870~910크레딧** (`drafts/sua-v2-cinematic-format.md` 6장) |
| 레퍼런스 | **cut03 정면 클로즈업 성공 스틸 1장 = 수아 레퍼런스** → cut01·02·04·05·06 키프레임 생성 시 참조 |
| 재생성 상한 | **컷당 2~3회** — 실패 원인을 하나만 바꿔 재시도 |
| Seed 기록 | Dreamina 「세부 정보」에 Seed 값이 노출되지 않음 → 채택 **후보 번호**로 기록 |

### 공통 비주얼 앵커 — 수아(Sua) · EP03 서울 지하철 (모든 컷 필수 · 한 글자도 바꾸지 말 것)

```text
cinematic 35mm film still, photorealistic, shallow depth of field, warm tungsten and cool fluorescent mixed light of a Seoul subway station concourse, subtle film grain, vertical 9:16. Sua: Korean woman in her early-to-mid 20s, long natural wavy dark brown hair, soft bright smile, natural makeup, wearing an ivory ribbed knit cardigan over a white top and small gold stud earrings.
```

### 조연 고정 문장 (등장하는 컷에 글자 그대로 복사)

```text
Emma: a foreign university exchange student in her early 20s, sandy-blonde hair in a low ponytail, light freckles, wearing a casual navy hoodie and a small beige backpack.
```
```text
the station attendant: a friendly Korean man in his 50s, short grey hair, navy uniform vest over a light blue shirt, plain unreadable name badge.
```

### 공통 네거티브 프롬프트

Dreamina에 네거티브 전용 칸이 없으면 각 프롬프트 끝에 `Avoid: …`로 붙인다.

```text
readable text, Korean or English letters on signs, logos, brand names, subway line numbers, watermarks, subtitles, captions, UI overlays, distorted faces, extra fingers, deformed hands, fused limbs, duplicate people, plastic skin, over-smoothed beauty filter, cartoon, anime, oversaturated colors, flat lighting, horizontal framing, motion blur, cuts between scenes
```

---

## 컷 요약 표

| 컷 | 편집 시간(초) | 클립 | 장면 | 카메라 무빙 | 대사(짧은 립싱크) | 비고 |
| --- | --- | --- | --- | --- | --- | --- |
| cut01 | 0.0–4.0 | 5s | 카드 태그 → **빨간 X** | OTS 느린 푸시인 | 없음 (SFX “삑!”) | 5초 클립 앞 4초 사용. 1.2초 프레임 = 썸네일 |
| cut02 | 4.0–9.0 | 5s | 엠마 “왜 안 돼?” → 수아 “어라…” | 미디엄 투샷, 핸드헬드 | 엠마 1문장 | 끝 1초에 수아가 카메라 쪽으로 고개 돌리기 시작 |
| cut03 | 9.0–14.0 | 5s | **프리즈 + 4th wall 턴** | 클로즈업 빠른 푸시인(스피드램프) | 수아 “Stop! 여기서 팁!…” | **수아 레퍼런스 기준 컷** |
| cut04 | 14.0–20.0 | 5s | 제지 → **HELP 버튼** → “잘못 찍었어요!” | 로우앵글 → 측면 패닝 | 수아 1문장 | 끝 1초 프리즈/슬로우 홀드 |
| cut05 | 20.0–26.0 | 5s | 역무원 해결 → 초록 화살표 ✅ | 미디엄 투샷, 사이드 드리프트 | 2짧은 문장 | 밝은 톤 전환 |
| cut06 | 26.0–32.0 | 5s | 플랫폼으로 + 윙크 인사 | 트래킹 풀아웃 | 수아 1문장 | 하단 중앙 비워 두기 → **Recap 카드** 편집에서 번인 |

---

## cut01 — 3초 훅: 카드 태그 → `삑!` 빨간 X (OTS · 클로즈업)

### Image Prompt (영문) — 그대로 복붙

```text
cinematic 35mm film still, photorealistic, shallow depth of field, warm tungsten and cool fluorescent mixed light of a Seoul subway station concourse, subtle film grain, vertical 9:16. Sua: Korean woman in her early-to-mid 20s, long natural wavy dark brown hair, soft bright smile, natural makeup, wearing an ivory ribbed knit cardigan over a white top and small gold stud earrings. Over-the-shoulder close-up from just behind Sua's left shoulder, looking down at the fare gate card reader: Emma's hand holds a plain matte cream transit card flat against the reader pad; the gate's small indicator panel glows with a bright red X symbol and a red LED ring, the glass flaps closed. Sua's ivory knit shoulder and dark wavy hair fill the left edge of the foreground, softly out of focus; Emma's navy hoodie sleeve and beige backpack strap are visible right beside the gate. In the blurred background three commuters in autumn coats wait in line with phones and bags. Cool fluorescent light on stainless steel, tense mood, shallow focus on the red X.
```

### Motion / Video Prompt (영문) — 그대로 복붙

```text
Over-the-shoulder slow push-in, continuous single shot, subtle handheld. 0-1s: Emma's hand taps the plain matte card on the reader pad. 1-2.5s: the indicator flashes a bright red X and the red LED ring blinks, the gate flaps stay shut. 2.5-5s: her hand hovers, taps once more, and the red X blinks again while commuters shift impatiently in the blurred background. The camera eases closer to the red X. No text, no subtitles.
```

### 한글 연출 메모
- 수아 왼쪽 어깨·흑갈색 웨이브 머리를 화면 왼쪽 보더에 걸쳐 **“수아 시점”**임을 알린다. 초점은 단말기의 **빨간 X**에.
- 0.5~1.5초 사이에 `삑! + 빨간 X`가 화면 중심에 터져야 3초 훅이 산다. 뒤 줄은 아웃포커스 3~4명.
- 대사 없음 — 오류음(“삑—!”)과 자막으로만 상황을 전달.

### 레퍼런스 고정 · 실패 방지 팁
- 이 컷은 수아 얼굴이 안 보인다 → **cut03 정면 스틸을 수아 레퍼런스로 걸어** 어깨 니트 톤·머리카락만 맞춘다.
- 단말기·카드에 글자가 생기면 폐기(`red X symbol only, no letters`). 두 번째 태그에 게이트가 열려 버리는 실패가 잦으니 `the gate flaps stay shut`를 유지.
- 손이 여러 개로 보이면 `Emma's hand`(단수)와 `single hand`를 강조해 재생성.

---

## cut02 — 갈등: 엠마 “어, 왜 안 돼?” → 수아 “어라…” (미디엄 투샷)

### Image Prompt (영문) — 그대로 복붙

```text
cinematic 35mm film still, photorealistic, shallow depth of field, warm tungsten and cool fluorescent mixed light of a Seoul subway station concourse, subtle film grain, vertical 9:16. Sua: Korean woman in her early-to-mid 20s, long natural wavy dark brown hair, soft bright smile, natural makeup, wearing an ivory ribbed knit cardigan over a white top and small gold stud earrings. Medium two-shot beside the fare gates: Emma (a foreign university exchange student in her early 20s, sandy-blonde hair in a low ponytail, light freckles, wearing a casual navy hoodie and a small beige backpack) looks at the gate indicator in flustered confusion, mouth slightly open mid-sentence, one hand still holding the plain matte cream transit card. Sua stands beside her, half-turned, eyebrows raised in a small "uh-oh" wince, glancing back over her shoulder toward the waiting line. Behind them three blurred commuters in autumn coats wait at the stainless-steel gates, one checking a phone, one sighing. Glass barriers, tiled floor, cool fluorescent light with a red X glow reflecting on the steel.
```

### Motion / Video Prompt (영문) — 그대로 복붙

```text
Handheld medium two-shot, continuous single shot. 0-2s: Emma turns toward Sua, flustered, gesturing at the red X on the gate indicator as she speaks quickly. 2-4s: Sua winces, glances back at the waiting commuters, then back to the gate. 4-5s: the camera slowly pushes toward Sua's face as her expression shifts and she begins to turn toward the lens. Background commuters fidget in soft focus. No text, no subtitles.
```

### 한글 연출 메모
- 35mm 미디엄 투샷. **엠마 왼쪽 · 수아 오른쪽**. 수아의 “어라…” 표정과 뒤돌아보는 시선이 Cut 3의 턴을 예고한다.
- 대사: **엠마** “어, 왜 안 돼? Wait—why?” / **수아** “어… 잠깐만.” (립싱크는 엠마 위주, 수아는 표정 위주)

### 레퍼런스 고정 · 실패 방지 팁
- 엠마 고정 문장을 글자 그대로 복사 — 금발 포니테일 · 네이비 후디 · 베이지 백팩이 컷마다 바뀌지 않게.
- 대사 입모양을 무리해서 맞추지 말 것. 컷 끝 1초에 **수아가 카메라 쪽으로 고개를 돌리기 시작하는 모션**만 확실하면 Cut 3과 매끄럽게 이어진다.
- 뒷줄 인물 얼굴이 뭉개지면 `blurred commuters in autumn coats, backs turned`으로 살짝 돌려 재생성.

---

## cut03 — 4th wall break: 프리즈 + “Stop! 여기서 팁!” (클로즈업 푸시인)

### Image Prompt (영문) — 그대로 복붙

```text
cinematic 35mm film still, photorealistic, shallow depth of field, warm tungsten and cool fluorescent mixed light of a Seoul subway station concourse, subtle film grain, vertical 9:16. Sua: Korean woman in her early-to-mid 20s, long natural wavy dark brown hair, soft bright smile, natural makeup, wearing an ivory ribbed knit cardigan over a white top and small gold stud earrings. Close-up of Sua turning to face the camera directly with a bright playful wink and a confident half-smile, one index finger raised toward the lens; her long wavy dark brown hair catches a warm rim light, the ivory ribbed knit cardigan is clearly visible. Behind her, the subway concourse is softly frozen: the red X gate and the blurred commuters look gently desaturated and motionless, like a film freeze-frame, shallow depth of field. Crisp cinematic key light on her face, tiny lens flare, playful "tip time" expression.
```

### Motion / Video Prompt (영문) — 그대로 복붙

```text
0-1.5s: Sua spins her head toward the camera and winks, raising one index finger; behind her the moving background drops into slow motion and gently desaturates. 1.5-5s: the camera snaps into a fast push-in close-up on her face with a slight speed ramp; she speaks confidently to the lens with a bright smile while the background commuters stay frozen. Subtle film-grain flicker, continuous single shot, no text, no subtitles.
```

### 한글 연출 메모
- **시리즈 시그니처 컷.** 9~10초에 수아가 카메라 정면으로 **확** 돌아보며 윙크 + 검지 손가락. 배경은 스피드램프 → 프리즈 + 살짝 탈색·블러.
- 대사: **수아** “Stop! 여기서 팁! 한국 지하철에선 이렇게 하세요!” — 5초 안에 끝나는 짧은 1문장(영어 서브 자막 병기).
- 편집에서 프리즈가 약하면 0.4초 슬로우 + 0.8~1.2초 정지 + 0.2초 화이트 플래시로 보정.

### 레퍼런스 고정 · 실패 방지 팁
- **이 컷의 성공 스틸 = 수아 레퍼런스 이미지의 기준**(정면 얼굴). 얼굴·머리·니트가 가장 잘 나온 후보 1장을 고른다.
- 윙크가 양 눈으로 번지거나 손가락이 여러 개로 보이면 주저 없이 재생성. `one index finger raised` 고정.
- 배경에 글자·역명이 생기면 폐기. 프리즈가 안 걸리면 모션의 `background drops into slow motion and gently desaturates` / `stay frozen`을 유지하고 편집에서 보정.

---

## cut04 — 팁 ①·②: 제지 → HELP 버튼 → “잘못 찍었어요!” (로우앵글 → 측면 패닝)

### Image Prompt (영문) — 그대로 복붙

```text
cinematic 35mm film still, photorealistic, shallow depth of field, warm tungsten and cool fluorescent mixed light of a Seoul subway station concourse, subtle film grain, vertical 9:16. Sua: Korean woman in her early-to-mid 20s, long natural wavy dark brown hair, soft bright smile, natural makeup, wearing an ivory ribbed knit cardigan over a white top and small gold stud earrings. Low-angle close-up beside a fare gate pillar: Sua crouches slightly and presses a round yellow-orange HELP call button on the gate pillar with her index finger; a small white indicator light turns on beside a tiny speaker grille. Her other hand gently holds back Emma's hand holding the plain matte cream transit card. Sua's face is in three-quarter profile, focused and reassuring; stainless-steel gate, glass barrier, tiled floor reflecting warm light, the red X glow soft in the background bokeh. No readable labels on the pillar.
```

### Motion / Video Prompt (영문) — 그대로 복붙

```text
Low-angle shot, continuous single shot with a smooth side pan. 0-1.5s: Sua gently covers Emma's hand to stop the repeated tapping. 1.5-3s: her index finger presses the yellow-orange HELP call button firmly and a small white indicator light turns on. 3-5s: the camera pans smoothly from the button up to Sua's face as she leans toward the speaker grille and speaks clearly, then nods toward the lens. Subtle handheld micro-shake, warm light on steel. No text, no subtitles.
```

### 한글 연출 메모
- 로우앵글에서 시작 → 호출 버튼 클로즈업 → 측면 패닝으로 수아 얼굴까지. **세 박자: ① 계속 찍지 말기(제지) → ② HELP 버튼 → ③ “잘못 찍었어요!”**
- 대사: **수아** “Don't panic-tap! Press HELP, and say: ‘잘못 찍었어요!’”

### 레퍼런스 고정 · 실패 방지 팁
- 버튼 옆 라벨에 글자가 생기면 폐기 — 무지로. 버튼은 **색으로 특정**(`round yellow-orange HELP call button`)해 시청자가 실제 버튼을 찾기 쉽게.
- 손이 두 사람 것이라 헷갈리면 `Sua's hand covers Emma's hand`로 단순화해 재생성.
- 수아가 정면이 아닌 3/4 측면이라 얼굴 일관성은 수아 레퍼런스 참조로 잡는다.

---

## cut05 — 팁 ③: 역무원 해결 → 초록 화살표 ✅ (미디엄 투샷 · 밝은 톤)

### Image Prompt (영문) — 그대로 복붙

```text
cinematic 35mm film still, photorealistic, shallow depth of field, warm tungsten and cool fluorescent mixed light of a Seoul subway station concourse, subtle film grain, vertical 9:16. Sua: Korean woman in her early-to-mid 20s, long natural wavy dark brown hair, soft bright smile, natural makeup, wearing an ivory ribbed knit cardigan over a white top and small gold stud earrings. Medium two-shot at the fare gate, brighter and warmer tone: the station attendant (a friendly Korean man in his 50s, short grey hair, navy uniform vest over a light blue shirt, plain unreadable name badge) leans in beside the gate, smiling and gesturing toward the reader; Emma smiles with relief, holding the plain matte cream transit card; Sua stands beside her with a happy nod. The gate indicator now glows with a clean green arrow symbol and a green LED ring, the glass flaps open. Warm light bloom, relieved cheerful mood.
```

### Motion / Video Prompt (영문) — 그대로 복붙

```text
Gentle side drift, medium two-shot, continuous single shot. 0-2s: the station attendant taps a plain staff card on the reader and explains with a friendly smile. 2-3s: the gate indicator switches from red to a clean green arrow and the glass flaps open smoothly. 3-5s: Emma taps her card, smiles brightly and steps through the gate; Sua gives a small happy nod. Warm light bloom, brighter mood. No text, no subtitles.
```

### 한글 연출 메모
- **밝은 톤으로 전환.** 역무원 등장 → 단말기가 빨간 X에서 **초록 화살표**로 → 엠마 통과 → 수아 고개 끄덕.
- 대사: **역무원** “네, 이제 되세요!” / **수아** “Same station, same line — 15 minutes, free re-tap!” (자막이 ‘15분 내 재승차’ 규칙을 설명)

### 레퍼런스 고정 · 실패 방지 팁
- 역무원 고정 문장을 글자 그대로 — 얼굴·제복이 컷마다 바뀌지 않게.
- **초록 ‘화살표’만** 두고 글자 금지. 빨간 X가 바로 초록으로 안 바뀌면 모션에 `the indicator switches from red to a clean green arrow`를 명시해 재생성.
- 엠마 백팩·후디, 수아 니트가 유지되는지 확인.

---

## cut06 — Payoff + Loop: 플랫폼으로 + 윙크 인사 (트래킹 풀아웃 · Recap 자리 비움)

### Image Prompt (영문) — 그대로 복붙

```text
cinematic 35mm film still, photorealistic, shallow depth of field, warm tungsten and cool fluorescent mixed light of a Seoul subway station concourse, subtle film grain, vertical 9:16. Sua: Korean woman in her early-to-mid 20s, long natural wavy dark brown hair, soft bright smile, natural makeup, wearing an ivory ribbed knit cardigan over a white top and small gold stud earrings. Wide tracking shot ahead of Sua and Emma as they walk briskly side by side along the subway concourse toward the platform stairs, both laughing; Sua glances back over her shoulder at the camera with a playful wink and a small wave; Emma's beige backpack bounces slightly. Motion-blurred commuters pass in soft focus, warm station lights and blurred overhead signs recede behind them. The lower middle third of the frame is kept clean and unobtrusive for a graphic overlay, shallow depth of field, upbeat ending mood.
```

### Motion / Video Prompt (영문) — 그대로 복붙

```text
Camera tracks backward at walking pace ahead of Sua and Emma, continuous single shot. 0-3s: they stride toward the platform stairs, laughing and chatting, the concourse lights glowing behind them. 3-5s: Sua turns her head to the camera, winks and waves goodbye while still walking; the camera pulls out gently to reveal the warm station corridor and ends on a bright cheerful frame. Subtle steady handheld, no text, no subtitles.
```

### 한글 연출 메모
- 정면 트래킹 풀아웃. 두 사람이 플랫폼 계단 쪽으로 경쾌하게 걸어가고, 마지막에 수아가 어깨너머 **윙크 + 손 인사**.
- 대사: **수아** “Now you're ready for the Seoul subway! 다음에 또 봐요!” / **엠마** “Thank you, Sua!”
- **하단 중앙(세로 56~68%)은 Recap 카드 자리로 비워 둔다** — 카드는 편집 단계에서 번인:
  `Recap / 잘못 찍었어요 · 호출 버튼 · 15분 내 재승차` + `I tapped wrong · HELP button · Re-tap within 15 min`
- 편집에서 끝 1초를 프리즈/슬로우 홀드해 Recap 카드를 읽을 시간을 준다.

### 레퍼런스 고정 · 실패 방지 팁
- 프롬프트에 글자 금지 — 간판·천장 안내판은 `blurred overhead signs`로. 카드는 절대 AI로 만들지 않는다.
- 두 사람의 걸음이 어색하면 “카메라가 뒤에서 따라가는” 구도로 바꿔 재생성해도 좋다(동일 앵커 유지).
- 마지막 프레임은 밝고 여유 있게 — 다음 편 Cut 1과 루프하기 좋은 톤.

---

## Seed / Reference 기록표 (생성할 때 채우기)

| 컷 | Image 후보 채택 (1~3) | 수아 레퍼런스 참조 | 채택 클립 파일 | 재생성 횟수 | 메모 |
| --- | --- | --- | --- | --- | --- |
| cut01 | | cut03 스틸 | `assets/sua-ep03/cut01.mp4` | | OTS·빨간 X |
| cut02 | | cut03 스틸 | `assets/sua-ep03/cut02.mp4` | | 엠마 투샷 |
| cut03 | | (원본 = 수아 레퍼런스) | `assets/sua-ep03/cut03.mp4` | | 정면 윙크 턴 |
| cut04 | | cut03 스틸 | `assets/sua-ep03/cut04.mp4` | | HELP 버튼 |
| cut05 | | cut03 스틸 | `assets/sua-ep03/cut05.mp4` | | 초록 화살표 |
| cut06 | | cut03 스틸 | `assets/sua-ep03/cut06.mp4` | | Recap 자리 비움 |

> Dreamina 「세부 정보」에는 Seed 값이 표시되지 않으므로 후보 번호·레퍼런스·재생성 횟수만 기록한다.

## 일관성 유지 가이드 (Seed / Reference 고정)

1. **앵커 문장 고정:** 공통 비주얼 앵커는 순서·철자 그대로, 모든 컷 이미지 프롬프트 맨 앞에 붙인다. 조연 문장도 등장 컷에 글자 그대로.
2. **이미지 먼저 (0크레딧):** Seedream 5.5 무제한 모드에서 6컷 키프레임을 먼저 나란히 놓고 — 수아 얼굴·머리·니트 톤, 앵글의 영화스러움, 손가락·글자 왜곡, 9:16 구도 — 를 확인한 뒤에만 영상으로 넘어간다.
3. **수아 레퍼런스 고정:** cut03 정면 클로즈업 성공 스틸 1장을 ‘수아 레퍼런스’로 지정하고, 나머지 컷 키프레임 생성 시 참조로 건다.
4. **키프레임 → 영상:** 성공 키프레임을 Dreamina `애셋 및 요소`에서 골라 `첫 번째 프레임`으로 장착 → Seedance 2.6(720P · 5s) + 모션 프롬프트. 영상 단계에서 구도·의상을 바꾸지 않는다.
5. **재생성 상한:** 컷당 2~3회. 한 번에 실패 원인 하나만 바꾼다(손 → 표정 → 글자 → 동선).
6. **글자·로고 금지:** 간판·역명·호선·카드사 로고·게이트 안내문 글자는 프롬프트에서 배제하고 배경 블러로. 자막·Recap 카드는 편집 단계에서 번인.
7. **립싱크 실패 시:** 그 컷을 다시 뽑지 않고 나레이션/TTS + 리액션 샷으로 전환해 편집에서 해결(`drafts/sua-v2-cinematic-format.md` 7장).

## 손가락·글씨·얼굴 왜곡 통합 체크

- [ ] 손: 카드 잡는 손·버튼 누르는 손 모두 손가락 5개, 단수(`Emma's hand`, `one index finger`). 두 손이 겹치면 단순화.
- [ ] 글씨: `no readable text, no logo` — 단말기는 **빨간 X / 초록 화살표 심볼만**, 버튼 옆 라벨은 무지, 천장 안내판은 블러.
- [ ] 얼굴: 수아는 cut03 레퍼런스와 동일 얼굴·머리·니트. 윙크는 한쪽 눈만. 조연 얼굴은 컷 간 동일.
- [ ] 인물 수: 배경 출근객은 3~4명 이하, 아웃포커스.
- [ ] 구도: 9:16 세로. 가로 구도가 나오면 폐기.

## 파일 저장 및 다음 단계

- 생성 클립: `assets/sua-ep03/cut01.mp4` … `cut06.mp4` (**로컬 전용, 커밋 금지** — `.gitignore` 등록됨)
- 대표 스틸: `assets/sua-ep03/cut01.png` … `cut06.png` (썸네일·레퍼런스용, 로컬 전용)
- 다음 단계: Claude Code가 `scripts/`에 FFmpeg 렌더링 스크립트를 작성 → 1080×1920 · 30fps · H.264/AAC · 32초 · 자막·Recap 카드·SFX 믹스 → `outputs/sua-ep03.mp4` (`CLAUDE.md` 2·4장).
