# 카카오엔터프라이즈 AI 공통과정

카카오엔터프라이즈 임직원의 AI 활용력을 높이기 위한 3시간 공통 과정의 자료 저장소입니다.
과정은 한 번으로 끝나지 않고 기수별로 계속 운영하며, 이 저장소가 자료의 정본입니다.

- 1기 일정: **2026-12-10**(100명), **2026-12-15**(100명). 두 회차는 같은 구성이고 따로 집계합니다.
- 대상: 대다수 비개발 직군. 도구는 Claude Team(약 80%) 또는 ChatGPT Business(약 20%), 전 직원 Gemini 기본 제공. 안내는 Claude를 기본으로 하고 ChatGPT 용어를 함께 적습니다.
- 모든 실습 데이터는 **가상**입니다. 실제 사내 데이터·개인정보는 넣지 않습니다.

## 과정 한눈에 보기

라이언은 카카오엔터프라이즈에 막 입사한 신입이고, 7층 **구름다방**에서 온보딩 중입니다.
라이언(VJ)이 궁금한 것을 묻고 참가자가 AI로 미션을 풀어 답하면 라이언의 **온보딩 로딩**이 올라가 100%가 됩니다.
미션을 제출하면 **포인트**가 쌓이고, 포인트로 럭키 드로우에 응모합니다(회차 당일 12:00·13:00 커피 추첨, 최종 추첨은 12/15 뒤).

| 미션 | 내용 | 포인트 |
|---|---|---|
| m0 | 내 AI에 회사 규칙 넣기 (rules.md 셋팅, 기본 태스크) | 10P |
| m1 | 아침 기사 브리핑을 한 번에 받아내기 | 10P |
| m2 | 메모로 주간보고 자동 초안 만들기 | 20P |
| m3 | 세 장의 계약 대장을 하나로, 만료 임박 건 찾기 | 40P |
| m4 | 어디까지 맡길까: 위임 카드와 숨은 지시 | 20P |
| m5 | 최고 난도: 다섯 장의 표를 이어 환불 대상 찾기 (회차별 A/B 변형) | 1000P |

미션 문구·포인트의 정본은 [`handson/missions.json`](handson/missions.json)과 [`points/points-1기.json`](points/points-1기.json)입니다. 위 표는 요약이며 둘이 다르면 JSON이 맞습니다.

## 폴더 구조

```
decks.md         발표 자료(구글 슬라이드) 링크 목록
ax-rules/        회사 AI 사용 규약 rules.md, 개발용 rules-coding.md
handson/         핸즈온 실습
  missions.json    미션 정본 (VJ·3D·실습 페이지가 함께 읽음, 정답 없음)
  missions.py      missions.json 생성기
  build_page.py    실습 페이지(index.html) 생성기
  index.html       실습 페이지 (data/ 옆에 두고 열기)
  data/            가상 데이터 (기준일 2026-12-01 고정)
office-world/    3D 오피스 월드 (7층 윤곽 + 구름다방)
  office-world-v0.2.html       구름다방 + AI VJ 부스 시제품 (더블클릭으로 열림)
  universe-office-world.html   이전 판(v0.1, 유니버스 단독)
  participant/                 참가자 모드: 라이언 VJ, POINT 보드, 태스크 카드 목록
    point-tasks.html           카테고리 탭 + 태스크 카드 목록 (이번 회차 강조, 다음 회차 흐리게)
    tasks-catalog.json         태스크 카드 문구 (새 태스크는 여기에 추가)
    participant-mode.js        3D 참가자 모드 (build_pm.py로 생성)
    admin-points.html          진행자용 포인트 편집·운영 시트 연결
points/          포인트 체계 (points-1기.json: 미션별 포인트, 회차, 추첨 규칙)
survey/          사전 설문 Google Apps Script
```

각 폴더의 자세한 사용법은 폴더 안 README에 있습니다.

## 발표 자료

강의 장표와 도구별 활용법 덱은 구글 슬라이드에 있고, 링크는 [`decks.md`](decks.md)에 모았습니다(본인만 보기라 권한이 있어야 열림).

## 실행해 보기

- 3D 구름다방: `office-world/office-world-v0.2.html`을 브라우저로 엽니다. 서버·인터넷이 필요 없습니다.
- 실습 페이지: `handson/index.html`을 엽니다.
- 다시 빌드: `cd handson && python3 missions.py . && python3 build_page.py .`

## 이 저장소에 없는 것 (비공개)

다음은 공개 저장소에 올리지 않고 프로젝트 내부에만 둡니다. `.gitignore`에도 막혀 있습니다.

- 정답·채점: `handson/facilitator/`(진행자 정답표), 정답을 계산하는 `handson/gen.py`, `quiz/`(진단 퀴즈와 정답표), `points/*.gs`(정답이 든 운영 시트 스크립트)
- 현장 사진, CEO 보고 PDF, PI 인터뷰 원문, 실명

## 수정하는 방법

1. `main`이 정본입니다. `main`에 직접 올리지 않습니다.
2. 수정마다 브랜치를 만들고(예: `handson/m3-문구수정`, `office-world/point-board`) PR을 올립니다. PR 하나에 주제 하나.
3. PR 설명에 무엇을 왜 바꿨는지, 화면이 바뀌면 캡처를 붙입니다.
4. 양 님이 확인하고 머지하면 반영됩니다. 머지된 PR이 곧 결재 기록입니다.
5. 회차를 마치면 태그를 붙여 그날 쓴 판을 남깁니다(예: `1기-1210`, `1기-1215`).

정답이나 실명이 들어간 파일은 PR에 넣지 않습니다. 실수로 올렸다면 머지하지 말고 알려 주세요.
