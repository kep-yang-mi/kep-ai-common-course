# 참가자 페이지 (라이언 온보딩)

POINT 태스크 목록과 핸즈온 실습 페이지를 한 화면으로 합친 참가자용 페이지입니다(11/29 양 님 결정). 참가자에게는 이 주소 하나만 줍니다.

- 카드의 **시작**을 누르면 그 자리에서 미션 상세(라이언 질문, 파일, 진행, Claude/ChatGPT 메뉴 안내, 요청문 복사, 제출할 것, 힌트)가 펼쳐집니다.
- **내 포인트**: 회사 구글 계정(LDAP)으로 본인 포인트만 봅니다. 다른 사람 점수·순위는 나오지 않습니다.
- 정본은 그대로: 미션 = `handson/missions.json`, 카드 문구 = `office-world/participant/tasks-catalog.json`, 포인트 = `points/points-1기.json`. 이 페이지는 셋을 읽어 만든 결과물입니다.
- 다시 만들기: 저장소 루트에서 `python3 participant/build.py` (`template.html` → `index.html`). 정답 파일과 채점 기준은 읽지도 넣지도 않습니다.

## 크루 웹앱 연결 (내 포인트·숙제 받기·제출)
- 운영 시트 Apps Script(v0.7)의 **크루 웹앱**을 회사 도메인 한정으로 배포하고, 그 `/exec` 주소를 `config.json`의 `myPointsUrl`과 `sheetWebAppUrl`에 넣습니다(지금 들어 있음).
- '내 포인트' 칸은 웹앱을 새 탭으로 엽니다. 본인 점수·완료 상태·응모권·티어만 보이고 순위·남의 점수는 없습니다.
- 카드의 **크루 웹앱에서 숙제 받기·제출** 버튼은 `…/exec?task=태스크ID`를 새 탭으로 엽니다. 웹앱 `?type=tasks`가 주는 submitUrl이 있으면 그것을 씁니다.
- 3D 구름다방 공개본(`office-world/gurum/build_crew.py`)도 같은 주소를 이 파일에서 읽습니다. 주소가 바뀌면 두 빌드를 다시 돌립니다.
