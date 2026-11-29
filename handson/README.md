# 공통과정 핸즈온 v0.4 (가상 데이터 · 실습 페이지 · VJ 태스크 데이터)

- `index.html` 실습 페이지 초안 (Claude 기본, ChatGPT 토글). `data/` 폴더와 같은 위치에 두고 엽니다.
- `missions.json` AI VJ·3D 구름다방·페이지가 함께 읽는 태스크 정본. 정답 없음.
- `data/` 가상 데이터 26개 (#5 최고 난도 회차별 A·B 각 5종 + 환불기준, #0 rules.md 사본 2종, #1 기사, #2 메모·양식, #3 계약 대장 3종 + 크레딧 변형 2종, #4 카드·메일·자료·규정)
- `facilitator/` 진행자 전용 정답표(`정답표_진행자용.md`, `answers.json`). 참가자에게 배포하지 않습니다.
- 다시 만들기: `python3 gen.py . && python3 missions.py . && python3 build_page.py .`
- 기준일 2026-12-01 고정. 모든 데이터는 가상입니다.

## v0.4 변경 (2026-11-28)
- 퀴즈 태스크 2개 추가(전원 기본, 각 10P, 참여형 채점): `q1` 10단계 진단 퀴즈(구글 폼, 제출 키 q1_step·q1_tool), `q2` AX 방향성 퀴즈(제출 키 q2_s1~q2_s7, 동의/비동의/잘 모르겠다). 순서는 q1 → q2 → m0.
- 모든 태스크에 `benefit`(효익 한 줄)과 `round`(this=이번 회차, next=다음 회차) 필드 추가. 지금은 전부 this.
- 새 제출 타입 `choice`(+`options`), q2 전용 `principles`, q1 전용 `form_url`(폼 생성 전이라 null).
- 퀴즈 해설·사례 방향은 facilitator/ 에만 있음.
