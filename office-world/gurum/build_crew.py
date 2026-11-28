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

# 4-2) 라이언 태스크 데이터(PM)를 저장소 정본으로 다시 채운다 (v15 원본에는 7개짜리 옛 목록이 들어 있음)
#      정본: handson/missions.json(미션 내용·slot·course_rules) + office-world/participant/tasks-catalog.json(카드 문구·라이언 대사)
#      + points/points-1기.json(포인트). 정답·채점 기준(verify, answers)은 넣지 않는다(허용 필드만 복사)
ROOT = os.path.join(os.path.dirname(OUT), "..", "..")
MS = json.load(open(os.path.join(ROOT, "handson", "missions.json"), encoding="utf-8"))
CAT = json.load(open(os.path.join(ROOT, "office-world", "participant", "tasks-catalog.json"), encoding="utf-8"))
PTS = json.load(open(os.path.join(ROOT, "points", "points-1기.json"), encoding="utf-8"))
PTOF = {t["id"]: t.get("points") for t in PTS.get("tasks", [])}
KEEP = ["zone", "minutes", "form", "stars", "steps", "prompt_template", "vj_intro", "vj_hint", "files", "files_by_session",
        "learn", "artifact", "benefit", "slot", "principles"]
MM = {m["id"]: m for m in MS["missions"]}
CR = MS.get("course_rules", {}) or {}
tasks = []
for c in CAT["tasks"]:
    m = MM.get(c.get("mission") or c["id"])
    t = {"id": c["id"], "round": c.get("round", "current"), "category": c.get("category"), "icon": c.get("icon", ""),
         "title": c["title"], "desc": c.get("desc", "")}
    if c.get("ryan"):
        t["ryan"] = c["ryan"]
    if c.get("benefit"):
        t["benefit"] = c["benefit"]
    if m:
        t.update({k: m[k] for k in KEEP if m.get(k) not in (None, "", [])})
        t["mtitle"] = m["title"]
        t["points"] = PTOF.get(m["id"], m.get("points"))
        t["round"] = {"this": "current", "next": "next"}.get(m.get("round"), t["round"])
        if m.get("form_url") and re.match(r"^https://(docs\.google\.com/forms/|forms\.gle/)", m["form_url"]):
            t["form_url"] = m["form_url"]
        t["submit"] = [q["question"] if isinstance(q, dict) else str(q) for q in m.get("submit", [])]
    else:
        t["points"] = c.get("points")
    tasks.append(t)
have = {t["id"] for t in tasks}
miss = [m["id"] for m in MS["missions"] if m["id"] not in have]
if miss:
    raise SystemExit("tasks-catalog.json에 없는 미션: " + ", ".join(miss))
SLOT_ORDER = ["basic", "opener", "solo", "party", "boss", "after"]
PMD = {"rounds": CAT["rounds"], "categories": CAT["categories"], "notices": [n for n in MS.get("notices", []) if isinstance(n, str)],
       "slots": [{"id": k, "label": CR.get("slots", {}).get(k, k)} for k in SLOT_ORDER],
       "onboarding": CR.get("onboarding", {}), "after_deadline": CR.get("after_deadline"), "tasks": tasks,
       "source": "kep-ai-common-course: handson/missions.json " + str(MS.get("version", "")) + " · tasks-catalog.json " + str(CAT.get("version", ""))}
s, n = re.subn(r"^const PM = \{.*?\};$", lambda _: "const PM = " + json.dumps(PMD, ensure_ascii=False) + ";", s, count=1, flags=re.M)
assert n == 1, "const PM"
cur = [t for t in tasks if t["round"] == "current"]
cur.sort(key=lambda t: SLOT_ORDER.index(t.get("slot", "after")) if t.get("slot") in SLOT_ORDER else 9)
SHORT = {"basic": "기본", "opener": "오프닝", "solo": "개인", "party": "파티", "boss": "도전", "after": "과정 후"}
rows = ", ".join("{ id: %s, name: %s, pt: %d }" % (json.dumps(t["id"]), json.dumps(SHORT.get(t.get("slot"), "") + " · " + (t.get("mtitle") or t["title"]).split(":")[-1].strip(), ensure_ascii=False), t.get("points") or 0) for t in cur)
s, n = re.subn(r"(const DEFAULT_POINTS = \{ title: 'POINT', sub: '[^']*', tasks: \[).*?(\] \};)", lambda mm: mm.group(1) + "\n  " + rows + "\n" + mm.group(2), s, count=1, flags=re.S)
assert n == 1, "DEFAULT_POINTS"
# 공개 간격(핸즈온 시작 뒤 분, 예시 값): 기본·오프닝 0, 개인·파티 15, 도전 60, 과정 후는 핸즈온 끝(90분)부터
OFF = {"basic": 0, "opener": 0, "solo": 15, "party": 15, "boss": 60, "after": 90}
offs = ", ".join("%s: %d" % (t["id"], OFF.get(t.get("slot"), 0)) for t in cur)
s, n = re.subn(r"offsets: \{ q1: 0,[^}]*\}", "offsets: { " + offs + " }", s, count=1)
assert n == 1, "offsets"
# 온보딩 %: course_rules.onboarding.steps(q1 + q2 + 미션 하나) 기준, 그 위는 보너스
a = "const pmPct = () => Math.round(100 * pmSt.done.filter(id => pmCurTasks().some(t => t.id === id)).length / pmCurTasks().length);"
assert s.count(a) == 1
s = s.replace(a, """const pmSteps = () => (PM.onboarding?.steps || []).map(k => k === 'mission_any' ? (PM.onboarding.mission_any || []).some(id => pmSt.done.includes(id)) : pmSt.done.includes(k));
const pmPct = () => { const st = pmSteps(); return st.length ? Math.round(100 * st.filter(Boolean).length / st.length) : 0; };
const pmBonus = () => Math.max(0, pmSt.done.filter(id => pmCurTasks().some(t => t.id === id)).length - pmSteps().filter(Boolean).length);""")
a = "$('#pmLoad').innerHTML = `<span>🦁 라이언은 온보딩중</span><i><s style=\"width:${pct}%\"></s></i><b>${pct}%</b>`;"
assert s.count(a) == 1
s = s.replace(a, "$('#pmLoad').innerHTML = `<span>🦁 라이언은 온보딩중</span><i><s style=\"width:${pct}%\"></s></i><b>${pct}%${pmBonus() ? ` · 보너스 +${pmBonus()}` : ''}</b>`"
                 " + `<small class=\"pm-rule\">${pct >= 100 ? '온보딩 완료! 수료 조건을 채웠어요. 남은 태스크는 보너스예요.' : '진단 퀴즈 · AX 퀴즈 · 미션 하나를 제출하면 100%'}</small>`;")
# 목록: track 대신 slot(기본 · 오프닝 · 개인 1개 · 파티 1개 · 도전 · 과정 후) 순서로 묶음
a = "+ PM.tracks.map(tr => `<h4>${esc(tr.label)}</h4>` + PM.tasks.filter(t => t.round === 'current' && t.track === tr.id).map(t => item(t, 'current')).join('')).join('')"
assert s.count(a) == 1
s = s.replace(a, "+ PM.slots.map(sl => { const ts = PM.tasks.filter(t => t.round === 'current' && t.slot === sl.id); return ts.length ? `<h4>${esc(sl.label)}</h4>` + ts.map(t => item(t, 'current')).join('') : ''; }).join('')")
s = s.replace("+ `<h4>6 · ${esc(PM.rounds.next.label)}</h4>`", "+ `<h4>${esc(PM.rounds.next.label)} <small>딤드 · 아직 시작 못 해요</small></h4>`")
s = s.replace("<span>2 · 내 회차</span>", "<span>내 회차</span>")
s = s.replace("<b>5 · 내 포인트</b>", "<b>내 포인트</b>")
# 카드: 라이언 대사(말풍선 대신 카드 맨 위 한 줄)와 과정 후 마감
a = "<p>${esc(t.desc || '')}</p>${t.placeholder ?"
assert s.count(a) == 1
s = s.replace(a, "${t.ryan ? `<p class=\"pm-ryan\">🦁 “${esc(t.ryan)}”</p>` : ''}<p>${esc(t.desc || '')}</p>${t.slot === 'after' && PM.after_deadline ? `<p class=\"pm-note\">과정 후 1주 태스크 · ${esc(PM.after_deadline.slice(5).replace('-', '/'))}까지 제출</p>` : ''}${t.placeholder ?")
CREW_CSS2 = ".pm-load .pm-rule{grid-column:1/-1;font-size:12px;opacity:.8;margin-top:2px}.pm-ryan{font-weight:600;margin:.2em 0 .4em}"
s = s.replace("</style>", CREW_CSS2 + "\n</style>", 1)

# 5) 남으면 안 되는 것 검사 (코드 주석의 사진 파일 이름 IMG_37xx는 이름만 있고 사진은 없음)
for bad in ("api.openai.com", "api.elevenlabs.io", "oaKey", "elKey", "xi-api-key", "/_blob/2849", "ref/${", "verify", "answers"):
    if bad in s:
        if bad == "ref/${":
            continue  # 겹쳐보기 코드의 템플릿만 남음(REFS가 비어 실제 요청 없음)
        raise SystemExit("남으면 안 되는 문자열: " + bad)
open(OUT, "w", encoding="utf-8").write(s)
print("office-world/gurum/index.html ok", len(src), "->", len(s))
