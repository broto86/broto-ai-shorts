# ep01 — Dreamina 실전 복붙 프롬프트 세트

- **편:** ep01 — 편의점 삼각김밥 건설 현장 (`drafts/ep01-miniature-pilot.md`)
- **화면비:** 9:16 세로 (1080×1920) · **컷당 5초 × 4컷 = 20초**
- **제작 순서 권장:** `Image 4컷 생성 → 구도·톤 확인 → Image-to-Video로 5초 클립 4개 변환`
- **저장 경로:** `assets/ep01/cut01.mp4` … `cut04.mp4` (로컬 전용 · gitignored — 커밋 금지)

> **복붙 방법:** 아래 각 컷의 `Image Prompt (영문)`은 공통 비주얼 앵커를 이미 맨 앞에 붙여 둔 **완전한 한 덩어리**다. 그대로 복사해 Dreamina Image 프롬프트에 넣으면 된다. 영상 변환 시에는 같은 컷의 `Motion / Video Prompt (영문)`를 Video 프롬프트에 붙여넣는다.

---

## 0. 공통 설정

| 항목 | 값 |
| --- | --- |
| 비율 / 해상도 | 9:16 세로, 1080×1920 (또는 지원 최고 해상도) |
| 컷 길이 | 5초 고정 × 4컷 = 20초 |
| 생성 모드 | Image 먼저 → Image-to-Video 변환 (일관성 ↑, 크레딧 절약) |
| 레퍼런스 | cut01 Image 성공본 1장을 **Reference 이미지**로 고정, cut02~04에 적용 |
| Seed | 컷 성공본의 Seed 번호를 아래 기록표에 반드시 메모 |
| 생성 상한 | **컷당 재생성 최대 2~3회** — 실패 원인을 프롬프트에서 고친 뒤 뽑는다 |

### 공통 비주얼 앵커 (모든 컷 필수 · 한 글자도 바꾸지 말 것)

```text
macro tilt-shift photography, photorealistic miniature diorama, 1:87 HO scale tiny construction workers in yellow safety helmets and orange vests, shallow depth of field, warm tungsten studio lighting, ultra-detailed texture, vertical 9:16
```

### 공통 네거티브 프롬프트

Dreamina에 네거티브 프롬프트 칸이 있으면 그대로 붙여넣고, 없으면 각 프롬프트 끝에 `Avoid: …`로 붙인다.

```text
text, letters, logo, brand name, readable signage, watermark, distorted hands, extra fingers, deformed faces, fused limbs, duplicate workers, plastic toy look, oversaturated, flat lighting, horizontal framing, motion blur, cuts between scenes
```

---

## 컷 요약 표

| 컷 | 길이(초) | 장면 | Dreamina 프롬프트 | 모션/카메라 | 비고 |
| --- | --- | --- | --- | --- | --- |
| cut01 | 5.0 | 3초 훅 — 거대한 손끝 vs 삼각김밥 건설 현장 | 아래 `cut01 — Image Prompt` | 느린 매크로 푸시인, 손끝 하강·작업자 대피 | 스케일 반전. 1.4초 프레임 = 썸네일 |
| cut02 | 5.0 | 디테일 — 밥알 쌓기 & 크레인 김 시트 인양 | 아래 `cut02 — Image Prompt` | 좌→우 매크로 돌리, 크레인 하강 | ASMR 질감 중심 |
| cut03 | 5.0 | 클라이맥스 — 띠지 마감 & 참깨 축포 | 아래 `cut03 — Image Prompt` | 로우 앵글 히어로, 느린 푸시인 | 무지 띠지(글자 금지) |
| cut04 | 5.0 | 완성 샷 + 루프 — 손 흔들기 → 손끝 재등장 | 아래 `cut04 — Image Prompt` | 천천히 풀아웃, 마지막 손끝 진입 | cut01로 무한 루프 |

---

## cut01 — 3초 훅: 거대한 손끝 vs 삼각김밥 건설 현장

### Image Prompt (영문) — 그대로 복붙

```text
macro tilt-shift photography, photorealistic miniature diorama, 1:87 HO scale tiny construction workers in yellow safety helmets and orange vests, shallow depth of field, warm tungsten studio lighting, ultra-detailed texture, vertical 9:16. Low-angle macro view on a glass convenience store refrigerated shelf at dawn: a neat row of glossy triangle kimbap wrapped in dark green seaweed, and the front kimbap is an active miniature construction site with tiny yellow scaffolding, a small yellow tower crane, stacked rice-grain blocks and a tiny work lamp. From the upper right corner a gigantic human fingertip with soft pink skin texture, softly out of focus, reaches down toward the front kimbap and fills one third of the frame. Tiny workers look up in alarm, one waving a red signal baton, another holding a tiny walkie-talkie. Strong scale contrast, sharp focus on the miniature workers and glossy seaweed texture, creamy bokeh of convenience store lights in the background.
```

### Motion / Video Prompt (영문) — 그대로 복붙

```text
Macro slow push-in, continuous single shot. 0-1s: quiet miniature construction site on the triangle kimbap, tiny workers hammering and carrying rice grains. 1-3s: a gigantic out-of-focus fingertip descends from the upper right corner; the workers freeze, wave red signal batons and flash tiny warning lights, the yellow tower crane swings away. 3-5s: the fingertip hovers just above the kimbap and stops; workers duck under the tiny scaffolding. Subtle handheld micro-shake, shallow depth of field, photorealistic miniature textures, no camera cuts, no text.
```

### 한글 설명
- 새벽 편의점 냉장 진열대, 매크로 로우 앵글. 맨 앞 삼각김밥 옆면에 초소형 비계·노란 타워크레인·작업자들이 공사 중이다.
- 1초쯤 오른쪽 위에서 **거대한 사람 손끝**이 내려오고, 3초 안에 작업자들이 빨간 신호봉을 흔들며 대피한다 → 첫 3초에 "스케일 반전 + 비상 상황" 훅 완성.
- 4~5초에는 손끝이 삼각김밥 바로 위에서 멈춰 다음 컷(디테일 작업)으로 긴장을 넘긴다.

### 실패 방지 팁
- **손은 손가락 끝 하나만**: `single fingertip, cropped by the frame edge, out of focus`. 손 전체나 여러 손가락이 들어오면 손가락 개수·관절 왜곡이 잘 생긴다.
- 손이 너무 커서 미니어처를 가리면 `fills one third of the frame`을 `one quarter`로 줄여 재생성.
- 편의점 간판·로고·가격표 글자가 들어가지 않게 `no text, no logo`. 매장은 무지 배경으로만.
- 손끝이 작업자보다 먼저·너무 크게 등장하면 훅이 약해진다 → Image 단계에서 손끝이 **오른쪽 위 가장자리**에 있고 작업자 3~5명이 또렷하게 보이는지 먼저 확인.

---

## cut02 — 디테일 작업: 밥알 쌓기 & 크레인 김 시트 인양

### Image Prompt (영문) — 그대로 복붙

```text
macro tilt-shift photography, photorealistic miniature diorama, 1:87 HO scale tiny construction workers in yellow safety helmets and orange vests, shallow depth of field, warm tungsten studio lighting, ultra-detailed texture, vertical 9:16. Close-up on top of the half-built triangle kimbap structure: a triangular frame of glossy white rice grains with tiny wooden scaffolding and a miniature yellow tower crane lowering a large dark-green seaweed sheet with ropes onto the rice frame, workers in yellow helmets and orange vests guiding the sheet with ropes and hand signals. On the left, tiny workers roll individual rice grains down a small ramp with a mini wheelbarrow; one worker stands on a ladder with a tiny hammer. Soft steam rising, dew on the seaweed, warm golden key light with cool fridge-light bokeh in the background.
```

### Motion / Video Prompt (영문) — 그대로 복붙

```text
Slow lateral macro dolly from left to right, continuous single shot. The yellow tower crane slowly lowers the huge dark-green seaweed sheet on ropes; workers at their sides wave hand signals and pull guide ropes, and the sheet settles gently onto the triangular rice frame. Individual rice grains roll down the tiny ramp and tumble into a neat row. A tiny hammer taps a corner. Soft steam drifts upward, dust motes sparkle in warm light. Shallow depth of field, photorealistic miniature textures, no camera cuts, no text.
```

### 한글 설명
- 삼각형 밥 구조물 위에서 밥알을 굴려 계단처럼 쌓고, 노란 타워크레인이 커다란 김 시트를 밧줄로 내려 덮는 디테일 작업 컷.
- 밥알 하나가 작업자 몸통만 한 스케일, 김에서 피어오르는 김과 이슬이 ASMR 질감을 담당한다.

### 실패 방지 팁
- 김 시트를 밧줄로 내리는 장면은 밧줄이 작업자 손과 뒤엉켜 손 왜곡이 잦다 → `workers at their sides pulling ropes`로 묘사하고 손 클로즈업은 피한다.
- 밥알이 너무 작게 나오면 `rice grains as big as the workers' torsos`로 크기 비유를 추가한다.
- 크레인 고리가 김 시트와 분리되거나 두 개로 보이면 Image부터 다시 뽑고, 영상은 성공 이미지에서만 변환한다.

---

## cut03 — 클라이맥스: 띠지 마감 & 참깨 축포

### Image Prompt (영문) — 그대로 복붙

```text
macro tilt-shift photography, photorealistic miniature diorama, 1:87 HO scale tiny construction workers in yellow safety helmets and orange vests, shallow depth of field, warm tungsten studio lighting, ultra-detailed texture, vertical 9:16. Hero shot of an almost-finished triangle kimbap standing like a tall glass skyscraper on a convenience store shelf: two miniature yellow cranes hoist a plain cream paper band with ropes around the kimbap body, workers on tiny scaffolding pull the ropes in rhythm. Golden sesame seeds begin to rain down from above like celebratory confetti, catching the warm light. Glossy seaweed texture, tiny red signal flags raised, soft steam, dramatic warm rim light, convenience store bokeh behind.
```

### Motion / Video Prompt (영문) — 그대로 복붙

```text
Macro low-angle hero shot, slow push-in, continuous single shot. Two yellow miniature cranes stay fixed in the frame and hoist the plain cream paper band around the kimbap; workers on scaffolding pull the ropes together and the band snaps neatly into place. A burst of golden sesame seeds drifts down like confetti in slow motion; workers raise both arms and wave tiny red flags. Warm light sweeps across the glossy seaweed surface. Shallow depth of field, photorealistic miniature textures, no camera cuts, no text.
```

### 한글 설명
- 클라이맥스. 빌딩처럼 우뚝 선 삼각김밥에 두 대의 크레인이 무지 크림색 띠지를 양쪽에서 당겨 두르고, 띠지가 자리 잡는 순간 참깨들이 축포처럼 쏟아진다. 작업자들이 양팔을 들어 환호한다.
- "띠지"는 글자 없는 무지 디자인으로 글씨 왜곡·상표 문제를 원천 차단한다.

### 실패 방지 팁
- 띠지에 글자를 넣지 말 것(`plain cream paper band`, `no text`). 글자·로고가 조금이라도 생기면 그 이미지는 폐기.
- 참깨가 '벌레/금색 먼지'처럼 보이지 않게 `golden sesame seeds, teardrop shape, like confetti`로 구체 묘사.
- 크레인 두 대가 영상 중에 합쳐지거나 사라지는 경우가 많다 → 2대를 같은 프레임에 고정한 이미지를 먼저 확정하고, 모션 프롬프트의 `two cranes stay fixed in the frame`을 유지.
- 환호하는 작업자 수는 3~5명으로 제한(군중이 많으면 얼굴·팔 왜곡).

---

## cut04 — 완성 샷 + 루프: 손 인사 → 손끝 재등장

### Image Prompt (영문) — 그대로 복붙

```text
macro tilt-shift photography, photorealistic miniature diorama, 1:87 HO scale tiny construction workers in yellow safety helmets and orange vests, shallow depth of field, warm tungsten studio lighting, ultra-detailed texture, vertical 9:16. Eye-level view of a convenience store refrigerated shelf: neat rows of finished glossy triangle kimbap wrapped in dark green seaweed with plain cream paper bands, the front one in crisp focus. On top of the front kimbap a row of tiny workers waves at the camera, one dismantling a small yellow crane, a tiny folded scaffolding beside them. At the top edge of the frame a huge out-of-focus human fingertip begins to enter, softly framing the shot. Warm dawn light, soft store bokeh, calm satisfied mood.
```

### Motion / Video Prompt (영문) — 그대로 복붙

```text
Slow steady pull-out and slight rise, continuous single shot: the camera reveals the full shelf of finished triangle kimbaps while the tiny workers on the front kimbap wave to the camera and bow politely; the miniature crane folds down and the scaffolding is dismantled. At the end, a huge out-of-focus fingertip enters from the top edge of the frame, preparing to loop back to the opening shot. Warm light fades gently, shallow depth of field, photorealistic miniature textures, no camera cuts, no text.
```

### 한글 설명
- 완성 샷 + 루프. 진열대에 가지런히 놓인 완성 삼각김밥들, 맨 앞 녀석 위에서 작업자들이 손을 흔들고 인사한다.
- 카메라가 천천히 빠지며 전체 진열대를 보여 주고, 마지막 1초에 위쪽에서 거대한 손끝이 다시 들어와 cut01 첫 프레임으로 자연스럽게 루프한다.

### 실패 방지 팁
- 루프용 손끝은 `top edge of frame, out of focus`만 보이게 → 마지막 컷에서 손이 과하게 등장하면 잘라내고 cut01 첫 프레임과 0.2초 크로스디졸브.
- 여러 삼각김밥 띠지에 글자가 생기지 않게 `plain cream paper bands`를 고정.
- 손 흔들기 동작은 작업자 수가 적을수록(3~4명) 자연스럽다.

---

## Seed / Reference 기록표 (생성할 때 채우기)

| 컷 | Image Seed | Video Seed | Reference 이미지 | 채택 클립 파일 | 재생성 횟수 |
| --- | --- | --- | --- | --- | --- |
| cut01 | | | (원본) | `assets/ep01/cut01.mp4` | |
| cut02 | | | cut01 성공 스틸 | `assets/ep01/cut02.mp4` | |
| cut03 | | | cut01 성공 스틸 | `assets/ep01/cut03.mp4` | |
| cut04 | | | cut01 성공 스틸 | `assets/ep01/cut04.mp4` | |

## 일관성 유지 가이드 (Seed / Reference 고정)

1. **앵커 문장 고정:** 공통 비주얼 앵커는 순서·철자 그대로, 모든 컷 프롬프트 맨 앞에 붙인다.
2. **Reference 이미지 고정:** cut01 Image 성공본 1장을 Reference로 지정하고 cut02~04 생성 시 참조로 걸어 톤·작업자 비율·조명을 맞춘다.
3. **Seed 기록:** 컷마다 채택 Seed 번호를 위 표에 적는다. 문장을 조금 고칠 때는 같은 Seed를 유지해 비교한다.
4. **이미지 → 영상 순서:** Image 4장을 먼저 나란히 놓고(작업자 키 대비, 안전모·조끼 색, 삼각김밥 크기, 배경 보케) 일치 여부를 확인한 뒤에만 영상으로 변환한다. 영상 단계에서 다시 구도를 바꾸면 실패율이 확 올라간다.
5. **컷당 5초 고정:** Dreamina 영상 길이는 5초로 뽑는다. 4컷이면 정확히 20초 — 편집에서 컷 길이를 맞추기 쉽다.
6. **재생성 상한:** 컷당 2~3회. 실패 원인(손·글자·크레인·군중)을 프롬프트에서 하나씩만 바꿔 본다.

## 손가락·글씨 왜곡 통합 체크

- [ ] 손: `single fingertip`, 화면 가장자리에서 잘림, 아웃포커스. 손 전체·주먹·손바닥 금지.
- [ ] 글씨: `no text, no logo, no letters`, 라벨은 `plain cream paper band`(무지 띠지). 브랜드·간판·가격표·패키지 디자인 금지.
- [ ] 사람: 작업자 3~5명 이하, 얼굴은 안전모 아래 작게. 정면 얼굴 클로즈업 금지.
- [ ] 구조물: 크레인은 1~2대, 밧줄은 `ropes at their sides`로 묘사해 손과 뒤엉키지 않게.
- [ ] 출력: 9:16, 1080×1920. 가로 구도로 나오면 바로 폐기.

## 파일 저장 및 다음 단계

- 생성 클립: `assets/ep01/cut01.mp4` … `cut04.mp4` (**로컬 전용, 커밋 금지** — `.gitignore` 등록됨)
- 대표 스틸: `assets/ep01/cut01.png` … `cut04.png` (썸네일·Reference용, 로컬 전용)
- 다음 단계: Claude Code가 `scripts/`에 FFmpeg 렌더링 스크립트를 작성해 1080×1920·30fps·H.264/AAC·20초·자막·사운드 믹스를 `outputs/ep01.mp4`로 출력한다 (`CLAUDE.md` 2·4장).
