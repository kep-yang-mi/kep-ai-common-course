# -*- coding: utf-8 -*-
"""구름다방 3D 크루용 공개본 생성기.
원본: 양 님 3D 관리자 페이지(구름다방 v15 묶음의 04_사이트/index.html, 비공개).
이 스크립트가 공개하면 안 되는 부분을 빼고 크루 화면만 남긴 office-world/gurum/index.html을 만든다.
- 빼는 것: AI 연동 탭(OpenAI·ElevenLabs 키 입력, 채색·나레이션 생성 코드), 기준 이미지 탭과 실사 사진 목록(REFS),
  artifact 전용 음원 주소(/_blob/...), 원본 겹쳐보기·마크업·컷 저장 같은 관리 도구 버튼과 오른쪽 관리 패널
- 남기는 것: 3D 구름다방, 라이언 태스크(#crew 모드 자동 시작), 라디오(ambience/*.mp3, bee_radio.mp3)
실행: python3 office-world/gurum/build_crew.py <원본 index.html 경로>
"""
import os, re, sys

src = open(sys.argv[1], encoding="utf-8").read()
s = src
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "index.html")


def cut_block(s, start_pat, end_pat, repl=""):
    i = s.find(start_pat)
    assert i >= 0, start_pat
    j = s.find(end_pat, i)
    assert j > i, end_pat
    return s[:i] + repl + s[j:]


def cut_func(s, head, repl):
    """head로 시작하는 함수 하나를 중괄호 짝을 세어 repl로 바꾼다."""
    i = s.find(head)
    assert i >= 0, head
    k = s.find("{", i)
    depth, n = 0, k
    while True:
        c = s[n]
        if c == "{":
            depth += 1
        elif c == "}":
            depth -= 1
            if depth == 0:
                break
        n += 1
    return s[:i] + repl + s[n + 1:]


# 1) AI 연동 탭: 버튼과 패널을 빼고, 다른 코드가 찾는 나레이션 버튼 자리만 숨겨서 남긴다
s = s.replace('<button role="tab" id="t-ai" aria-controls="tab-ai" aria-selected="false">AI 연동</button>', "")
s = cut_block(s, '<div role="tabpanel" id="tab-ai" hidden>', "\n  </section>",
              '<div role="tabpanel" id="tab-ai" hidden><button id="vjPlay" hidden disabled></button><a id="vjDl" hidden></a><p id="vjState" hidden></p></div>')
s = cut_func(s, "function aiInit() {", "function aiInit() { /* 공개본: AI 연동 없음 */ }")
s = cut_func(s, "function renderAiCuts() {", "function renderAiCuts() { }")
s = cut_func(s, "async function colorize() {", "async function colorize() { }")
s = cut_func(s, "async function makeNarration() {", "async function makeNarration() { }")
s = cut_func(s, "async function previewTTS() {", "async function previewTTS() { }")
for pat in (r"const DEFAULT_PROMPT = `.*?`;\n", r"const DEFAULT_SCRIPT = `.*?`;\n"):
    s, n = re.subn(pat, "", s, count=1, flags=re.S)
    assert n == 1, pat

# 2) 실사 사진: 기준 이미지 탭 버튼을 빼고 사진 목록을 비운다(패널은 코드가 찾으므로 빈 채로 둔다)
s = s.replace('<button role="tab" id="t-refs" aria-controls="tab-refs" aria-selected="false">기준 이미지</button>', "")
s, n = re.subn(r"const REFS = \[.*?\n\];", "const REFS = [];", s, count=1, flags=re.S)
assert n == 1
s, n = re.subn(r"ref: 'IMG_\d+'", "ref: ''", s)
s = s.replace("<p>카카오엔터프라이즈 7층 · 도면 + 실사 15장 기준 · 채색 3D와 그레이박스를 오가며 앵글·컷을 만듭니다 (채색 3D 버튼)</p>",
              "<p>카카오엔터프라이즈 7층 구름다방 · 라이언 태스크와 정오의 라디오</p>")

# 3) artifact 전용 음원 주소 빼기(로컬 mp3가 같은 자리에 있음)
s, n = re.subn(r'<source src="/_blob/[0-9a-f]{32}" type="audio/webm">', "", s)
assert n == 4, n

# 4) 크루 모드: 늘 라이언 태스크로 시작, 관리 패널과 도구 숨김
s = s.replace("if (/#crew\\b/.test(location.hash)) setTimeout(() => pmToggle(true), 800);",
              "if (!/#take=/.test(location.hash)) setTimeout(() => pmToggle(true), 800);")
s = s.replace("<h1>구름다방 3D 세트</h1>", "<h1>구름다방 · 라이언 온보딩</h1>")
CREW_CSS = """
/* 크루 공개본: 관리 도구 숨김 */
.app{grid-template-columns:minmax(0,1fr)!important}
.app>.panel,#btnCut,#btnAddAngle,#ctx,#btnOverlay,#btnMark,#markUndo,#markSave,#btnCopy,#btnPNG,#btnPM,
label[for="aspect"],#aspect,label[for="scale"],#scale,[data-tg="edges"],[data-tg="clay"],[data-tg="color"],[data-tg="tex"],[data-tg="people"]{display:none!important}
"""
s = s.replace("</style>", CREW_CSS + "</style>", 1)
# 원본은 artifact 페이지라 문서 머리(charset)가 없다. 서버가 인코딩을 안 알려 주면 한글이 깨지고 페이지가 멈추므로 넣는다
if "<meta charset" not in s[:500]:
    s = '<!doctype html>\n<meta charset="utf-8">\n<meta name="viewport" content="width=device-width, initial-scale=1">\n' + s
s = s.replace("<title>구름다방 그레이박스</title>", "<title>구름다방 · 라이언 온보딩</title>", 1)

# 4-1) 크루 웹앱 연결: participant/config.json의 myPointsUrl(운영 시트 웹앱 /exec)을 읽어
#      태스크 제출 버튼은 …/exec?task=ID, 내 포인트는 …/exec 를 새 탭으로 연다
import json
cfg = json.load(open(os.path.join(os.path.dirname(OUT), "..", "..", "participant", "config.json"), encoding="utf-8"))
app = cfg.get("myPointsUrl") or cfg.get("sheetWebAppUrl") or ""
if app and not re.match(r"^https://script\.google\.com/[\w/.-]+/exec$", app):
    raise SystemExit("config.json의 웹앱 주소 형식이 이상합니다: " + app)
a0 = "const PM_FORM = {};"
assert s.count(a0) == 1
s = s.replace(a0, "const CREW_APP = " + json.dumps(app) + ";\nconst PM_FORM = CREW_APP ? Object.fromEntries(PM.tasks.map(t => [t.id, CREW_APP + '?task=' + encodeURIComponent(t.id)])) : {};")
s = s.replace("${PM_FORM[t.id] ? '구글 폼으로 제출' : '제출 표시 (시연)'}", "${PM_FORM[t.id] ? '크루 웹앱에서 숙제 받기·제출' : '제출 표시 (시연)'}")
a1 = "(10P = 1장, 운영 확인 뒤 확정)<br>"
assert s.count(a1) == 1
s = s.replace(a1, "(10P = 1장, 운영 확인 뒤 확정)${CREW_APP ? ` · <a href=\"${CREW_APP}\" target=\"_blank\" rel=\"noopener\">내 포인트 보기 ↗</a>` : ''}<br>")

# 5) 남으면 안 되는 것 검사 (코드 주석의 사진 파일 이름 IMG_37xx는 이름만 있고 사진은 없음)
for bad in ("api.openai.com", "api.elevenlabs.io", "oaKey", "elKey", "xi-api-key", "/_blob/2849", "ref/${", "verify", "answers"):
    if bad in s:
        if bad == "ref/${":
            continue  # 겹쳐보기 코드의 템플릿만 남음(REFS가 비어 실제 요청 없음)
        raise SystemExit("남으면 안 되는 문자열: " + bad)
open(OUT, "w", encoding="utf-8").write(s)
print("office-world/gurum/index.html ok", len(src), "->", len(s))
