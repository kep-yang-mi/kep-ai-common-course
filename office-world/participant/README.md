# 구름다방 참가자 모드 (채색 세트 + 라이언 VJ)

양 님 채색 세트(구름다방_채색세트.zip의 gurum-greybox)를 기준으로 만든 참가자용 사본입니다. 원본 index.html은 바꾸지 않았습니다.

## 쓰는 법
1. 이 폴더의 `index-participant.html`, `participant-mode.js`, `admin-points.html` 세 파일을 채색 세트의 `gurum-greybox` 폴더(index.html 옆)에 넣습니다.
2. start.command로 로컬 서버를 켜고 `http://localhost:8765/index-participant.html`을 엽니다.
3. 오른쪽 아래 **참가자 모드 켜기**를 누릅니다.
4. 진행자: 같은 서버에서 `http://localhost:8765/admin-points.html`을 열어 운영 시트 주소를 연결하거나, 연결 전 임시 포인트를 고칩니다. 다시 누르거나 Esc를 누르면 원래 편집 화면으로 돌아옵니다.

## 사본에서 바뀐 것 (원본 대비 2줄)
- `init3d(); ...` 다음 줄: `window.GB = { THREE, scene, applyAngle, PRESETS, controls, camera, state, setVis, peopleGroup };`
- `</body>` 앞: `<script src="participant-mode.js"></script>`

## 포인트 방식 (11/27 기준: missions.json v0.3+notices · points-1기.json v0.5)
- 3D 메뉴 디스플레이 2번(MENU)을 **POINT** 화면으로 덮었습니다. 태스크별 포인트와 제출 수·확인 대기 포인트가 보입니다.
- 흐름: POINT 보드에서 태스크 **가져가기**(표시만) → 라이언 VJ 소개·힌트 → 자리에서 풀기 → 카운터에서 **구글 폼으로 제출**(태스크가 미리 골라진 폼, `submitUrl`). 순서는 자유, 한 번에 하나씩.
- 포인트는 **제출 즉시 적립하지 않습니다.** 운영 시트가 판정한 뒤 확정합니다(진행자 채점 없음). 3D 화면은 시트에 쓰지 않습니다.
- 태스크 = missions.json 미션(id 그대로, 정본). 포인트는 points-1기.json의 같은 id 값, 없으면 missions.json의 points: m0 10P · m1 10P · m2 20P · m3 40P · m4 20P · m5 최고 난도 1000P. 보너스 없음. 10P = 럭키 드로우 응모권 1장.
- m5는 회차별 자료(files_by_session)를 그날 날짜로 골라 보여 줍니다. 해당 날짜가 아니면 기본 files(5A)를 씁니다.
- `admin-points.html`: 운영 시트 웹 앱 주소(script.google.com/…/exec)를 넣으면 참가자 화면이 `?type=tasks`로 포인트와 폼 주소를 읽습니다(시트 값 우선). 주소가 없으면 위 기본값으로 동작합니다. 시트 연결 전 임시 포인트를 고치면 시트에도 같은 값을 넣어야 합니다.
- 라이언 VJ가 첫 화면에서 missions.json `notices`(참가 회차 고르기, 12:00·13:00 추첨)를 읽어 줍니다. 패널과 POINT 화면에는 다음 잔잔바리 추첨 시각이 보입니다(회차 날짜가 아니면 "회차 당일 12:00·13:00").
- 개인 점수는 읽지도 보여 주지도 않습니다(개인 순위 비공개).

## 다시 빌드할 때
missions.json이나 points-1기.json이 바뀌면 빌드 스크립트(build_pm.py, 원본 경로는 Claude 작업 폴더 기준)로 participant-mode.js·admin-points.html을 다시 만듭니다. handson/facilitator/(answers.json, 정답표_진행자용.md)는 읽지 않으며, 빌드 뒤 두 정답 파일과 값 비교로 정답이 들어가지 않았는지 확인합니다.

## POINT 태스크 목록 (11/28)
- `point-tasks.html`: 첨부 화면처럼 분류 탭 + 아이콘·제목·설명·효익 한 줄·시작 버튼 카드 목록. 이번 회차(12/10·12/15) 태스크는 강조, 다음 회차 태스크는 흐리게(시작 불가). 위에 라이언 온보딩 로딩 %가 보입니다.
- `시작`을 누르면 `index-participant.html#take=m1`처럼 3D 구름다방으로 넘어가 그 질문을 바로 받습니다. 3D 안의 POINT 보드도 같은 카드로 압축해 보여 줍니다.
- 태스크 추가: `tasks-catalog.json`의 tasks에 한 덩어리(id, round current/next, category, icon, title, desc, benefit, ryan)를 더하고 다시 빌드합니다. mission이 있으면 시간·형태·포인트는 missions.json/points-1기.json 값을 씁니다. missions.json에 새 미션이 생기면 목록에 자동으로 붙습니다(문구는 비어 있음).
- 다음 회차 H1~H8은 업무 허브 스레드 초안(확정 전) 제목으로 넣었고 포인트는 "확정 전"입니다.

## 세계관 (11/28)
- 라이언은 오늘 입사한 신입 VJ, 참가자는 라이언의 온보딩을 돕는 선배입니다. 라이언이 미션마다 질문(catalog의 ryan)을 하고, 선배가 답(제출)할 때마다 온보딩 로딩이 오릅니다(이번 회차 질문 수 기준, 6개면 100%).

## 참가자 모드에서 하는 일
- 자리 6곳을 누르면 그 앵글로 이동: POINT 보드(C-01) · 라이언 VJ(새 앵글 PM-VJ, 위치는 추측) · 창가 좌석(C-05) · 전경 파티(C-08) · 카운터 제출(C-07) · 도움(C-03)
- 라이언 VJ: 채색 세트에 있던 라이언 대역(인물 A, 픽업 카운터 뒤)을 그대로 쓰고, 다른 인물은 숨깁니다. VJ 자리에서는 라이언 머리 위 말풍선에 미션 소개(vj_intro)나 힌트(vj_hint)가 뜹니다.
- 드래그·휠 조작과 W/A/S/D·Q/E/R/F·방향키 이동을 막고, 편집 도구 막대를 숨깁니다.
- 글자 19px, 버튼 높이 48px 이상. 390px 폭에서는 아래쪽 패널로 바뀝니다.

## 미션과 정답
- 미션은 handson/missions.json에서 허용 필드만 넣었습니다. 진행자용 정답 파일(handson/facilitator/)은 넣지 않았습니다.
- 정답 파일 값과 겹치는 문자열은 기준일, 공개 질문 문구, 공개 선택지 이름뿐입니다(값 비교로 확인).
- participant-mode.js가 하는 네트워크 요청은 진행자가 연결한 운영 시트 주소(script.google.com)에서 ?type=tasks를 읽는 것뿐입니다. 제출은 구글 폼 새 탭으로 하고, 패널의 입력 칸은 메모용입니다.

## 확인이 필요한 것
(라이언 IP: 카카오 자회사라 사용 가능, 11/27 양 님 확인)
- 채색 세트의 AI 채색 기능은 ref 사진을 외부(OpenAI)로 보냅니다. 참가자 모드는 이 기능을 쓰지 않습니다.
