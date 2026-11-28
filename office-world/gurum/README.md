# 3D 구름다방 크루 공개본 (v15 기준)

양 님이 만든 구름다방 3D 관리자 페이지 v15(비공개)에서 크루 화면만 남긴 공개본입니다.

- 열면 바로 라이언 태스크 모드로 시작합니다. 특정 태스크는 `#take=m1`처럼 엽니다.
- 라디오 음원: `ambience/onair_0*.mp3`(KEP Ambience, DJ Bee 멘트 포함), `bee_radio.mp3`
- 공개본에서 뺀 것: 공간 실사 사진과 기준 이미지 탭, AI 연동 탭(OpenAI·ElevenLabs 키 입력, 채색·나레이션 생성), 원본 겹쳐보기·마크업·컷 저장 같은 관리 도구

## 다시 만들기
관리자 페이지가 바뀌면 그 `index.html` 경로를 넣어 다시 생성합니다.

```
python3 office-world/gurum/build_crew.py <구름다방 묶음>/04_사이트/index.html
```

스크립트가 API 주소·키 입력칸·실사 사진 목록·채점 기준이 남아 있으면 멈춥니다.
