# 공통과정 핸즈온 v0.3 (가상 데이터 · 실습 페이지 · VJ 미션 데이터)

- `index.html` 실습 페이지 초안 (Claude 기본, ChatGPT 토글). `data/` 폴더와 같은 위치에 두고 엽니다.
- `missions.json` AI VJ·3D 구름다방·페이지가 함께 읽는 미션 정본. 정답 없음.
- `data/` 가상 데이터 26개 (#5 최고 난도 회차별 A·B 각 5종 + 환불기준, #0 rules.md 사본 2종, #1 기사, #2 메모·양식, #3 계약 대장 3종 + 크레딧 변형 2종, #4 카드·메일·자료·규정)
- `facilitator/` 진행자 전용 정답표(`정답표_진행자용.md`, `answers.json`). 참가자에게 배포하지 않습니다.
- 다시 만들기: `python3 gen.py . && python3 missions.py . && python3 build_page.py .`
- 기준일 2026-12-01 고정. 모든 데이터는 가상입니다.
