# KEP AI 업무 규칙 · 개발 추가분 (v0.5 · 원문 Rules.md v0.3 기준)

rules.md에 이어 붙여 쓴다.

- 회사 소스코드는 회사 계정으로, 회사 PC의 로컬 Claude Code·Codex에서만 다룬다. 웹·클라우드 세션 사용은 [미정]이라 쓰지 않는다. 고객사 코드는 넣지 않는다.
- diff를 보여 주고 테스트를 돌린 뒤 커밋한다. 권한이 필요한 명령은 무엇을 하는지 먼저 설명하고, 승인 창의 명령은 읽은 뒤에 승인한다.
- 처음에는 plan(Manual) 모드나 읽기 전용으로 쓴다. 회사 PC에서 `bypassPermissions`, Codex `danger-full-access`·`--yolo`·`--ask-for-approval never`를 쓰지 않는다.
- Claude Code는 `.claude/settings.json`의 `permissions.deny`에 `Read(./.env)`, `Read(./.env.*)`, `Read(./secrets/**)`를 둔다. Codex는 파일별 읽기 차단에 기댈 수 없으니 `.env`·키 파일을 레포 밖에 두고 열지 않는다.
- AI가 만든 코드에도 팀 리뷰 정책과 브랜치 보호를 그대로 적용한다. 리뷰 없이 머지하지 않는다.
- 시크릿을 하드코딩하지 않는다. SAST/DAST 취약점을 무시하지 않는다. 오픈소스를 추가하면 라이선스와 취약점(SCA)을 확인해 보고한다.
- 팀의 CLAUDE.md·AGENTS.md를 따르고, 반복되는 실수는 그 파일을 고치자고 제안한다. 코드 변경으로 낡은 ADR·런북은 갱신을 제안한다.
