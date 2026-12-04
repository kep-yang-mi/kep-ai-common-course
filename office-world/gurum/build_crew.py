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

# ★ 테스트 기간 스위치 (양 님 11/29): True면 날짜·시각 잠금 없이 모든 태스크가 열림.
#   12/10 전에 False로 바꾸고 다시 빌드하면 잠금이 돌아오고, 참가자 브라우저에 남은 테스트 기록(진행 중·열림)도 자동으로 지워짐.
#   서버(운영 시트) 쪽 테스트 제출 삭제는 운영 시트에서 따로 함.
TEST_OPEN_ALL = True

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
        "learn", "artifact", "benefit", "slot", "principles", "rule_questions"]
MM = {m["id"]: m for m in MS["missions"]}
CR = MS.get("course_rules", {}) or {}
tasks = []
for c in CAT["tasks"]:
    m = MM.get(c.get("mission") or c["id"])
    t = {"id": c["id"], "round": c.get("round", "current"), "category": c.get("category"), "icon": c.get("icon", ""),
         "title": c["title"], "desc": c.get("desc", "")}
    if c.get("dj"):  # 4-22: 카드 소개 화자 = 구름다방 DJ (라이언은 말하지 않음, 카탈로그 0.4부터 ryan → dj)
        t["dj"] = c["dj"]
    if c.get("benefit"):
        t["benefit"] = c["benefit"]
    if m:
        t.update({k: m[k] for k in KEEP if m.get(k) not in (None, "", [])})
        t["mtitle"] = m["title"]
        if m.get("tutorial"): t["tut"] = 1  # 단계별 튜토리얼 페이지 handson/tutorial/<id>.html 있음 (내용은 싣지 않음)
        t["points"] = PTOF.get(m["id"], m.get("points"))
        t["round"] = {"this": "current", "next": "next"}.get(m.get("round"), t["round"])
        if m.get("form_url") and re.match(r"^https://(docs\.google\.com/forms/|forms\.gle/|kep-yang-mi\.github\.io/kep-ai-common-course/)", m["form_url"]):
            t["form_url"] = m["form_url"]
        t["submit"] = [q["question"] if isinstance(q, dict) else str(q) for q in m.get("submit", [])]
        if t.get("steps"):
            t["steps"] = [x.replace("POINT 제출 폼", "크루 웹앱 제출 화면(카드의 ‘제출’ 단계)") for x in t["steps"]]
    else:
        t["points"] = c.get("points")
    tasks.append(t)
# 4-20 e) 세 화면 공통 짧은 이름(missions[].short, 핸즈온 v0.18~): 카드·목록 제목 = '#번호 짧은 이름' (예: #6 라이언의 실수 찾기, 퀴즈2 AX 방향성 퀴즈). short가 없으면 예전 제목
for t in tasks:
    m = MM.get(next((c.get("mission") or c["id"] for c in CAT["tasks"] if c["id"] == t["id"]), t["id"]))
    if m and m.get("short"):
        t["title"] = ((m.get("zone") or "") + " " + m["short"]).strip()
have = {t["id"] for t in tasks}
miss = [m["id"] for m in MS["missions"] if m["id"] not in have]
if miss:
    raise SystemExit("tasks-catalog.json에 없는 미션: " + ", ".join(miss))
SLOT_ORDER = ["basic", "opener", "solo", "party", "boss", "after"]
PMD = {"rounds": CAT["rounds"], "categories": CAT["categories"], "notices": [n for n in MS.get("notices", []) if isinstance(n, str)],
       "slots": [{"id": k, "label": CR.get("slots", {}).get(k, k)} for k in SLOT_ORDER],
       "onboarding": CR.get("onboarding", {}), "after_deadline": CR.get("after_deadline"),
       "badge_deadline": CR.get("badge_deadline"), "badge": (CR.get("badge") or {}).get("all_of", []), "tasks": tasks,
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
s = s.replace(a, "${t.ryan ? `<p class=\"pm-ryan\">🦁 “${esc(t.ryan)}”</p>` : ''}<p>${esc(t.desc || '')}</p>${t.round === 'current' && ((PM.badge || []).includes(t.id) || t.slot === 'after') && (PM.badge_deadline || PM.after_deadline) ? `<p class=\"pm-note\">📅 ${t.slot === 'after' ? '과정 후 태스크 · ' : ''}${esc(pmKD(t.slot === 'after' ? (PM.after_deadline || PM.badge_deadline) : PM.badge_deadline))}까지 제출</p>` : ''}${t.placeholder ?")
CREW_CSS2 = ".pm-load .pm-rule{grid-column:1/-1;font-size:12px;opacity:.8;margin-top:2px}.pm-ryan{font-weight:600;margin:.2em 0 .4em}"
s = s.replace("</style>", CREW_CSS2 + "\n</style>", 1)

# 4-3) 크루 화면 검토 반영(GPT 검토 11/29, 직접 확인함)
#  (a) 회차별 기록: 12/10·12/15 각각 받은 태스크·열어 본 제출 페이지를 따로 저장. 잠금은 '내가 고른 회차의 당일'에만 풀림
#  (b) 제출: 크루 웹앱(제출 페이지)을 여는 것만으로는 완료가 아님. '제출 페이지 열림 · 확인 대기'로 두고,
#      완료·포인트는 크루 웹앱 ?type=me(JSONP, 회사 계정 로그인, 본인 것만)가 submitted라고 할 때만 표시
# v16 원본(카드 전달 영상 PM_CLIP·pmHandoff)인지: 몇몇 치환 대상 문구가 다름
V16 = "function pmHandoff(" in s
def rep(s, a, b, cnt=1):
    assert s.count(a) == cnt, (s.count(a), a[:80])
    return s.replace(a, b)
a_old = "let pmOn = false, pmCur = null, pmSt = { taken: [], done: [] }, pmOpenSeen = null, pmPhaseSeen = null;\ntry { pmSt = { ...pmSt, ...JSON.parse(localStorage.getItem('gb:pm') || '{}') }; } catch (e) { }\nconst pmSave = () => { try { localStorage.setItem('gb:pm', JSON.stringify(pmSt)); } catch (e) { } refreshPointsScreen(); pmRender(); };"
a_new = """let pmOn = false, pmCur = null, pmOpenSeen = null, pmPhaseSeen = null, pmMe = null, pmMeAt = 0, pmMeState = '';
let pmAll = { session: '', by: {} }; // 회차별 기록 { session, by: { '2026-12-10': { taken: [], opened: [] } } }
try { const raw = JSON.parse(localStorage.getItem('gb:pm2') || 'null'); if (raw && raw.by) pmAll = raw; else { const old = JSON.parse(localStorage.getItem('gb:pm') || '{}'); if (old.session) pmAll.session = old.session; } } catch (e) { }
const pmBucket = () => { const k = pmSession() || '_'; return (pmAll.by[k] ||= { taken: [], opened: [] }); };
const pmNormS = v => { const m = String(v || '').match(/12\\D?(\\d{1,2})\\D*$/) || String(v || '').match(/-12-(\\d{2})/); const d = m ? '2026-12-' + String(m[1]).padStart(2, '0') : ''; return PM.rounds.current.sessions.includes(d) ? d : ''; };
function pmConfirmed() { // 크루 웹앱이 '제출됨'이라고 한 태스크만 완료
  if (!pmMe?.ok) return []; const ms = pmNormS(pmMe.session); if (ms && pmSession() && ms !== pmSession()) return [];
  return Object.keys(pmMe.tasks || {}).filter(id => pmMe.tasks[id]?.submitted);
}
const pmSt = { get session() { return pmAll.session; }, set session(v) { pmAll.session = v; },
  get taken() { return pmBucket().taken; }, get opened() { return pmBucket().opened; }, get done() { return pmConfirmed(); } };
const pmSave = () => { try { localStorage.setItem('gb:pm2', JSON.stringify(pmAll)); } catch (e) { } refreshPointsScreen(); pmRender(); };
function pmFetchMe(force) { // 크루 웹앱 JSONP: 로그인한 본인 것만 돌려줌. 막히면(로그인·쿠키) 상태만 표시
  if (!CREW_APP || (!force && Date.now() - pmMeAt < 15000)) return; pmMeAt = Date.now(); pmMeState = 'loading';
  const cb = '__pmMe' + Date.now(), sc = document.createElement('script'); let done = false;
  const end = st => { if (done) return; done = true; pmMeState = st; try { delete window[cb]; } catch (e) { } sc.remove(); pmSave(); if (pmCur && !$('#pmCard').hidden) pmCard(pmCur); };
  window[cb] = d => { pmMe = d; if (d?.ok && !pmAll.session && pmNormS(d.session)) pmAll.session = pmNormS(d.session); end(d?.ok ? 'ok' : 'login'); };
  sc.onerror = () => end('blocked'); setTimeout(() => end('blocked'), 12000);
  sc.src = CREW_APP + '?type=me&callback=' + cb; document.head.appendChild(sc);
}
const pmMeNote = () => !CREW_APP ? '크루 웹앱 주소가 아직 없어요(시연).' : pmMeState === 'ok' ? '' : pmMeState === 'loading' ? '크루 웹앱에서 내 제출을 확인하는 중…' : pmMeState === 'login' ? '회사 구글 계정으로 크루 웹앱에 로그인하면 내 제출이 여기 반영돼요.' : '여기서는 제출 확인을 못 불러왔어요. 크루 웹앱의 내 포인트에서 확인해 주세요.';"""
s = rep(s, a_old, a_new)
# 잠금: 고른 회차의 당일에만
s = rep(s, "  return pmSessionDay() ? real : null;\n}", "  return pmSession() && pmSession() === new Date().toLocaleDateString('sv-SE') ? real : null;\n}")
s = rep(s, "ph === 'off' ? '오늘은 회차 날이 아니라 모두 잠겨 있어요 (회차: ' + PM.rounds.current.sessions.map(s => s.slice(5).replace('-', '/')).join(' · ') + ')'",
        "ph === 'off' ? (pmSt.session && pmSessionDay() ? `내가 고른 회차(${pmSt.session.slice(5).replace('-', '/')})는 오늘이 아니라 잠겨 있어요` : '오늘은 회차 날이 아니라 모두 잠겨 있어요 (회차: ' + PM.rounds.current.sessions.map(s => s.slice(5).replace('-', '/')).join(' · ') + ')')")
# 카드: 닫기, 제출 상태 3단계(받음 → 제출 페이지 열림·확인 대기 → 제출 확인됨)
s = rep(s, "pmCur = t; const cat = PM.categories.find(c => c.id === t.category) || {}, taken = pmSt.taken.includes(t.id), done = pmSt.done.includes(t.id), next = t.round !== 'current';",
        "pmCur = t; const cat = PM.categories.find(c => c.id === t.category) || {}, taken = pmSt.taken.includes(t.id), done = pmSt.done.includes(t.id), opened = pmSt.opened.includes(t.id), next = t.round !== 'current';")
s = rep(s, "<div class=\"pm-head\"><span class=\"pm-ico\">", "<button class=\"pm-x\" id=\"pmClose\" aria-label=\"카드 닫기\">✕</button><div class=\"pm-head\"><span class=\"pm-ico\">")
s = rep(s, "${done ? '<span class=\"pm-done\">✓ 제출함 · 운영 확인 뒤 포인트 확정</span>' : taken ? `<button class=\"primary\" id=\"pmSubmit\">${PM_FORM[t.id] ? '크루 웹앱에서 숙제 받기·제출' : '제출 표시 (시연)'}</button>` : '<button class=\"primary\" id=\"pmTake\">이 태스크 받기</button>'}",
        "${done ? `<span class=\"pm-done\">✓ 제출 확인됨${pmMe?.tasks?.[t.id]?.points != null ? ' · ' + esc(String(pmMe.tasks[t.id].points)) + 'P' : ''}</span>` : opened ? `<span class=\"pm-wait\">📨 제출 페이지 열림 · 확인 대기</span><button class=\"primary\" id=\"pmCheck\">제출 확인하기</button><button id=\"pmSubmit\">제출 페이지 다시 열기</button>` : taken ? `<button class=\"primary\" id=\"pmSubmit\">${PM_FORM[t.id] ? '크루 웹앱에서 숙제 받기·제출' : '제출 페이지 (준비 중)'}</button>` : '<button class=\"primary\" id=\"pmTake\">이 태스크 받기</button>'}")
s = rep(s, "${taken && !done && !PM_FORM[t.id] ? '<p class=\"pm-note\">제출 폼 주소가 아직 없어요(운영 시트 연결 전). 지금은 이 브라우저에 제출 표시만 남아요.</p>' : ''}",
        "${opened && !done ? `<p class=\"pm-note\">크루 웹앱에서 제출을 마치면 확인 뒤 라이언 온보딩이 올라가요. ${esc(pmMeNote())}</p>` : ''}${taken && !PM_FORM[t.id] ? '<p class=\"pm-note\">제출 주소가 아직 없어요(운영 시트 연결 전).</p>' : ''}")
s = rep(s, "const st = pmSt.done.includes(t.id) ? '<em class=\"ok\">제출함</em>' : pmSt.taken.includes(t.id)",
        "const st = pmSt.done.includes(t.id) ? '<em class=\"ok\">제출 확인</em>' : pmSt.opened.includes(t.id) ? '<em class=\"go\">확인 대기</em>' : pmSt.taken.includes(t.id)")
# 내 포인트: 크루 웹앱 값만
s, n = re.subn(r"\$\('#pmFoot'\)\.innerHTML = `<b>내 포인트</b> 확인 대기 \$\{myPt\.toLocaleString\(\)\}P · 응모권 약 \$\{tickets\}장 \(10P = 1장, 운영 확인 뒤 확정\)",
               lambda _: "$('#pmFoot').innerHTML = `<b>내 포인트</b> ${pmMe?.ok ? `${Number(pmMe.total || 0).toLocaleString()}P · 응모권 ${Number(pmMe.tickets || 0)}장 (크루 웹앱 기준)` : esc(pmMeNote() || '크루 웹앱에서 확인돼요')} <button class=\"mini-btn\" id=\"pmRefresh\">새로고침</button>", s, count=1)
assert n == 1, "pmFoot"
# 클릭 처리: 제출은 '열림'만 기록, 확인은 크루 웹앱에서
s, n = re.subn(r"    if \(e\.target\.id === 'pmSubmit'\) \{.*?return; \}\n",
               lambda _: """    if (e.target.id === 'pmSubmit') { const u = PM_FORM[pmCur.id]; if (!u) { toast('제출 주소가 아직 없어요.'); return; } window.open(u, '_blank', 'noopener'); if (!pmSt.opened.includes(pmCur.id)) pmSt.opened.push(pmCur.id); pmSave(); pmCard(pmCur); pmBubble('제출 페이지를 열었어요. 거기서 제출을 마치고 돌아오면 확인해서 라이언 온보딩에 반영할게요.'); return; }
    if (e.target.id === 'pmCheck' || e.target.id === 'pmRefresh') { pmFetchMe(true); toast('크루 웹앱에서 내 제출을 확인하고 있어요.'); return; }
    if (e.target.id === 'pmClose') { $('#pmCard').hidden = true; return; }
    if (e.target.closest('#pmLoad') && matchMedia('(max-width:700px)').matches) { $('#pmPanel').classList.toggle('pm-min'); return; }
""", s, count=1, flags=re.S)
assert n == 1, "pmSubmit"
s = rep(s, "  if (!/#take=/.test(location.hash)) setTimeout(() => pmToggle(true), 800);\n  if (/#take=",
        "  pmFetchMe(true); addEventListener('focus', () => pmFetchMe()); // 제출 탭에서 돌아오면 다시 확인\n  if (!/#take=/.test(location.hash)) setTimeout(() => pmToggle(true), 800);\n  if (/#take=")
# (c) 모바일: 회차·태스크 목록은 아래쪽 시트(라이언 바를 누르면 접힘), 카드는 화면 전체
s = rep(s, "@media (max-width:700px){.pm-panel{display:none}.pm-card{left:8px;width:auto;top:auto;max-height:58%}}",
        "@media (max-width:700px){.pm-panel{position:fixed;left:0;right:0;top:auto;bottom:0;width:auto;max-height:46vh;z-index:20;border-radius:16px 16px 0 0;box-shadow:0 -6px 20px rgba(0,0,0,.2);padding-bottom:max(10px,env(safe-area-inset-bottom))}"
        ".pm-panel.pm-min{max-height:none;height:auto;overflow:hidden}.pm-panel.pm-min>:not(#pmLoad){display:none}.pm-load{cursor:pointer;min-height:44px}"
        "body.pm-on{padding-bottom:48vh}.pm-card{position:fixed;inset:0;width:auto;max-height:none;border-radius:0;z-index:30;padding:16px 16px max(16px,env(safe-area-inset-bottom));font-size:15px}"
        ".pm-card button,.pm-card .mini-btn{min-height:44px}.pm-radio{top:8px;max-height:72px}.pm-radio p{font-size:13.5px}}")
CREW_CSS3 = (".pm-x{position:sticky;top:0;float:right;min-width:44px;min-height:44px;border:0;background:#f2f2f2;border-radius:50%;font-size:18px;margin:-4px -4px 0 8px;z-index:1}"
             ".pm-wait{display:inline-block;background:#fff4cc;border-radius:8px;padding:6px 10px;margin-right:6px;font-weight:600}"
             # (d) 제작용 표시 숨김: 카메라 수치, 키보드·이동 패드 안내, 천장·유리 토글
             "\n#info,.left>p.small,.pad,.tools:has(#step),[data-tg=\"ceiling\"],[data-tg=\"glass\"]{display:none!important}")
s = s.replace("</style>", CREW_CSS3 + "\n</style>", 1)
s = rep(s, "먼저 왼쪽에서 내 참가 회차를 골라 주세요.", "먼저 태스크 목록에서 내 참가 회차를 골라 주세요.")
#  (e) 미리보기(리허설): 주소에 ?preview=1 을 붙이면 날짜·시각 잠금 없이 모든 이번 회차 태스크가 열림(기록은 같은 회차별 저장)
s = rep(s, "function pmNowMin() {", "const PM_PREVIEW = PM_OPEN_ALL || /[?&#]preview(=1|=true)?(&|#|$)/.test(location.search + location.hash);\nfunction pmNowMin() {\n  if (PM_PREVIEW) return 23 * 60 + 59;")
# 테스트 기간에 쌓인 브라우저 기록은 스위치를 끄면 한 번에 비움
s = rep(s, "const pmBucket = () =>", "const PM_OPEN_ALL = " + ("true" if TEST_OPEN_ALL else "false") + "; // 테스트 기간 스위치(build_crew.py TEST_OPEN_ALL)\ntry { if (PM_OPEN_ALL) pmAll.test = true; else if (pmAll.test) { pmAll = { session: '', by: {} }; localStorage.removeItem('gb:pm2'); } } catch (e) { }\nconst pmBucket = () =>")
s = rep(s, "$('#pmList').innerHTML = `<p class=\"pm-clock\">${clock}", "$('#pmList').innerHTML = `${PM_PREVIEW ? `<p class=\"pm-clock pm-prev\">🧪 ${PM_OPEN_ALL ? '테스트 기간' : '미리보기 모드'} · 날짜 잠금 없이 모든 태스크가 열려 있어요 (테스트 기록은 나중에 일괄 삭제)</p>` : ''}<p class=\"pm-clock\">${PM_PREVIEW ? '' : clock}")
#  (f) 열린 태스크는 '받기'와 동시에 태스크 링크(크루 웹앱 ?task=ID)로 바로 이동
s = rep(s, "'<button class=\"primary\" id=\"pmTake\">이 태스크 받기</button>'",
        "`<button class=\"primary\" id=\"pmTake\">${PM_FORM[t.id] ? '이 태스크 받기 · 크루 웹앱에서 열기 ↗' : '이 태스크 받기'}</button>`")
s, n = re.subn(r"    if \(e\.target\.id === 'pmTake'\) \{.*?return; \}\n",
               lambda _: """    if (e.target.id === 'pmTake') { if (!pmSt.taken.includes(pmCur.id)) pmSt.taken.push(pmCur.id); const u = PM_FORM[pmCur.id]; if (u) { window.open(u, '_blank', 'noopener'); if (!pmSt.opened.includes(pmCur.id)) pmSt.opened.push(pmCur.id); } pmSave(); pmCard(pmCur); pmBubble(u ? '크루 웹앱에서 태스크를 열었어요. 거기서 풀고 제출하면 확인 뒤 라이언 온보딩에 반영돼요.' : '태스크를 받으셨네요. 자리에서 풀고, 다 되면 카운터에서 제출해 주세요.'); return; }
""", s, count=1, flags=re.S)
assert n == 1, "pmTake"
s = s.replace(".pm-wait{", ".pm-prev{background:#e8f4ff!important;color:#1f5fa8}.pm-clock:empty{display:none}.pm-wait{", 1)

# 4-4) 참가자 UX(GPT 참가자 시점 피드백 11/29, 양 님 수료 기준 확정: 퀴즈 2개 + 회사 규칙 설정(#0)이면 수료, 실습은 선택·보너스)
RULE = "퀴즈 2개 + 회사 규칙 설정(#0)이면 수료, 실습은 선택(보너스)"
s = rep(s, "진단 퀴즈 · AX 퀴즈 · 미션 하나를 제출하면 100%", RULE)
s = rep(s, "온보딩 완료! 수료 조건을 채웠어요. 남은 태스크는 보너스예요.", "온보딩 완료! 수료 조건을 채웠어요. 실습은 보너스예요.")
# (1) 첫 화면 안내 + (2) '처음이라면 이 순서' 버튼
GUIDE = """const pmFirst = () => { const req = ['q1', 'q2', 'm0'].map(id => PM.tasks.find(t => t.id === id)).filter(Boolean); return req.find(t => !pmSt.done.includes(t.id) && !pmSt.opened.includes(t.id)) || PM.tasks.find(t => t.id === 'm6') || req[0]; };
function pmGuide() {
  const has = id => pmSt.done.includes(id) || pmSt.opened.includes(id), quiz = ['q1', 'q2'].filter(has).length, prac = PM.tasks.some(t => t.round === 'current' && !['q1', 'q2', 'm0'].includes(t.id) && has(t.id));
  const step = (ok, txt) => `<li class="${ok ? 'ok' : ''}">${ok ? '✓' : '○'} ${txt}</li>`;
  return `<div class="pm-guide"><b>오늘은 라이언의 첫 출근을 도와주세요.</b><p>먼저 내 참가 회차를 고르세요. 필수 과정을 마친 뒤, 내 업무와 가까운 실습을 선택하면 됩니다. 처음이라면 ‘라이언 보고서의 실수 찾기’를 추천해요. 실습이 끝나면 내 업무에 다시 쓸 요청문 하나를 가져갈 수 있어요.</p>`
    + `<ol>${step(!!pmSt.session, '회차 선택')}${step(quiz === 2, `퀴즈 2개 (${quiz}/2)`)}${step(has('m0'), '회사 규칙 설정(#0)')}${step(prac, '실습 고르기 · 선택')}${step(pmPct() >= 100, '제출 확인 → 수료')}</ol>`
    + `<button class="primary" id="pmStart">처음이라면 이 순서로 ▶ ${esc((pmFirst() || {}).title || '')}</button></div>`;
}
function pmRender() {"""
s = rep(s, "function pmRender() {", GUIDE)
s = rep(s, "  const groups = `<div class=\"pm-sess\">", "  const groups = pmGuide() + `<div class=\"pm-sess\">")
# 필수·선택을 크게 구분
s = rep(s, "return ts.length ? `<h4>${esc(sl.label)}</h4>` + ts.map(t => item(t, 'current')).join('') : ''; }",
        "return ts.length ? (sl.id === 'basic' ? `<h4 class=\"pm-req\">필수 · 수료 조건 <small>퀴즈 2개 + 회사 규칙 설정(#0)</small></h4>` : (sl.id === 'opener' ? '<p class=\"pm-split\">여기부터는 선택 · 보너스 포인트</p>' : '') + `<h4>선택 · ${esc(sl.label)}</h4>`) + ts.map(t => item(t, 'current')).join('') : ''; }")
# (3) #0 카드: 쓰는 도구를 고르면 그 도구 단계만
TOOL_STEPS = {
  "claude": ["claude.ai 왼쪽 메뉴에서 ‘프로젝트’ → ‘새 프로젝트’를 누르고 이름을 ‘KEP AI 실습’으로 만드세요.",
             "프로젝트 화면 오른쪽 ‘프로젝트 지침(Instructions)’의 편집을 눌러 rules.md 본문을 붙여 넣고 저장하세요. 길이 제한에 걸리면 1·2·3·5장만 넣습니다.",
             "그 프로젝트 안에서 새 대화를 열고 ‘개인 API 키로 로그인하는 법 알려 줘’라고 물어 보세요."],
  "chatgpt": ["ChatGPT 왼쪽 메뉴에서 ‘프로젝트’ → ‘새 프로젝트’를 누르고 이름을 ‘KEP AI 실습’으로 만드세요.",
              "프로젝트 이름 옆 ⋯ → ‘지침(Instructions)’에 rules.md 본문을 붙여 넣고 저장하세요. 프로젝트가 없으면 설정 → 개인 맞춤 → 맞춤형 지침에 넣습니다.",
              "그 프로젝트 안에서 새 대화를 열고 ‘개인 API 키로 로그인하는 법 알려 줘’라고 물어 보세요."],
  "gemini": ["Gemini 왼쪽 메뉴에서 ‘Gem 관리자’ → ‘새 Gem’을 누르세요.",
             "‘요청사항(지침)’ 칸에 rules.md 본문을 붙여 넣고 이름을 ‘KEP AI 실습’으로 저장하세요.",
             "그 Gem으로 대화를 열고 ‘개인 API 키로 로그인하는 법 알려 줘’라고 물어 보세요."],
}
TOOLJ = json.dumps(TOOL_STEPS, ensure_ascii=False)
# (4) 카드 순서 통일: ① 파일 받기 → ② 요청문 복사 → ③ AI에서 실행 → ④ 제출
old_card = """    ${t.steps ? `<h4>이렇게 해요</h4><ol>${li(t.steps)}</ol>` : ''}
    ${t.prompt_template ? `<h4>요청문 <button class="mini-btn" id="pmCopy">복사</button></h4><pre>${esc(t.prompt_template)}</pre>` : ''}
    ${pmFiles(t).length ? `<h4>실습 파일</h4><p class="pm-files">${pmFiles(t).map(f => `<a href="${HANDSON}${encodeURI(f)}" target="_blank" rel="noopener">${esc(f.split('/').pop())}</a>`).join('')}</p>` : ''}
    ${t.submit?.length ? `<h4>제출할 것</h4><ol>${li(t.submit)}</ol>` : ''}
    ${t.vj_hint ? `<details><summary>라이언에게 힌트 듣기</summary><p>${esc(t.vj_hint)}</p></details>` : ''}"""
new_card = """    ${(() => { let n = 0; const H = x => `<h4 class="pm-step"><i>${++n}</i> ${x}</h4>`, tool = pmAll.tool || 'claude', ts = t.id === 'm0' ? PM_TOOL_STEPS[tool] : null;
      return (pmFiles(t).length ? H('파일 받기') + `<p class="pm-files">${pmFiles(t).map(f => `<a href="${HANDSON}${encodeURI(f)}" target="_blank" rel="noopener" download>${esc(f.split('/').pop())}</a>`).join('')}</p>` : '')
      + (t.prompt_template ? H('요청문 복사 <button class="mini-btn" id="pmCopy">복사</button>') + `<pre>${esc(t.prompt_template)}</pre>` : '')
      + H('AI에서 실행') + (ts ? `<p class="pm-tools">내 도구: ${Object.keys(PM_TOOL_STEPS).map(k => `<button class="mini-btn${k === tool ? ' on' : ''}" data-pmtool="${k}" aria-pressed="${k === tool}">${{ claude: 'Claude', chatgpt: 'ChatGPT', gemini: 'Gemini' }[k]}</button>`).join('')}</p><ol>${li(ts)}</ol>` : t.steps ? `<ol>${li(t.steps)}</ol>` : '')
      + (t.vj_hint ? `<details><summary>라이언에게 힌트 듣기</summary><p>${esc(t.vj_hint)}</p></details>` : '')
      + H('제출') + (t.submit?.length ? `<ol>${li(t.submit)}</ol>` : '') + '<p class="pm-note">아래 버튼으로 크루 웹앱을 열어 답을 내면 돼요.</p>'; })()}"""
s = rep(s, old_card, new_card)
s = rep(s, "const PM_VOICE = {};", "const PM_TOOL_STEPS = " + TOOLJ + "; // #0 도구별 화면 단계(메뉴 이름은 도구 업데이트로 조금 다를 수 있음)\nconst PM_VOICE = {};")
# (5) 제출 뒤 확인 대기: 어디서 확인하고 다음에 뭘 할지
s = rep(s, "${opened && !done ? `<p class=\"pm-note\">크루 웹앱에서 제출을 마치면 확인 뒤 라이언 온보딩이 올라가요. ${esc(pmMeNote())}</p>` : ''}",
        "${opened && !done ? `<div class=\"pm-pending\"><b>제출했는데 그대로인가요?</b><ol><li>크루 웹앱에서 마지막 ‘제출’ 버튼까지 눌렀는지 확인하세요.</li><li>${CREW_APP ? `<a href=\"${CREW_APP}?type=mepage\" target=\"_blank\" rel=\"noopener\">내 포인트 ↗</a>` : '내 포인트'}에서 이 태스크가 점수로 보이면 제출된 거예요. 사진·링크 문항은 진행자 확인 뒤 바뀔 수 있어요.</li><li>여기서 ‘제출 확인하기’를 누르면 라이언 온보딩에 반영돼요. 그동안 다음 태스크를 해도 돼요.</li></ol>${pmMeNote() ? `<small>${esc(pmMeNote())}</small>` : ''}<button class=\"mini-btn\" id=\"pmNextTask\">다음 태스크 보기 ▶</button></div>` : ''}")
# (6) 새 미션 공개: 보던 카드는 그대로, '새 미션 도착' 알림을 눌러야 열림
s = rep(s, "if (nt) { pmBubble(pmRadioLine(nt)); " + ("pmHandoff(nt, true)" if V16 else "pmCard(nt)") + "; pmAnnounce(nt); }",
        "if (nt) { pmBubble(pmRadioLine(nt)); pmAnnounce(nt); const nb = $('#pmNew'); nb.dataset.pmt = nt.id; const nn = pmOpened().filter(t => !pmOpenSeen.split(',').includes(t.id)); if (nn.length > 1) nb.dataset.newid = nn[0].id; nb.textContent = nn.length > 1 ? `🆕 새 미션 ${nn.length}개 도착 · 눌러서 보기` : `🆕 새 미션 도착 · ${nt.title}`; nb.hidden = false; }")
s = rep(s, "<audio id=\"pmAudio\" preload=\"none\"></audio>", "<audio id=\"pmAudio\" preload=\"none\"></audio><button id=\"pmNew\" class=\"pm-new\" hidden></button>")
s = rep(s, "    if (e.target.id === 'pmClose') {",
        """    if (e.target.id === 'pmNew') { const t = PM.tasks.find(x => x.id === e.target.dataset.pmt); e.target.hidden = true; if (t) pmCard(t); return; }
    if (e.target.id === 'pmStart') { const t = pmFirst(); if (t) pmCard(t); if (!pmSt.session) toast('먼저 내 참가 회차(12/10 또는 12/15)를 골라 주세요.'); return; }
    if (e.target.id === 'pmNextTask') { const t = pmFirst() && !pmSt.done.includes(pmFirst().id) && pmFirst().id !== pmCur.id ? pmFirst() : PM.tasks.find(x => x.round === 'current' && !pmSt.done.includes(x.id) && !pmSt.opened.includes(x.id) && pmIsOpen(x)); if (t) pmCard(t); else toast('지금 열린 태스크는 모두 받았어요.'); return; }
    { const tb = e.target.closest('[data-pmtool]'); if (tb) { pmAll.tool = tb.dataset.pmtool; pmSave(); pmCard(pmCur); return; } }
    if (e.target.id === 'pmClose') {""")
# data-pmt 클릭 처리(목록)가 pmNew보다 먼저 잡지 않도록 pmNew는 data-pmt 대신 별도 처리 → 목록 핸들러가 [data-pmt]를 먼저 보므로 pmNew에는 dataset 이름을 바꿈
s = s.replace("nb.dataset.pmt = nt.id;", "nb.dataset.newid = nt.id;").replace("PM.tasks.find(x => x.id === e.target.dataset.pmt); e.target.hidden = true;", "PM.tasks.find(x => x.id === e.target.dataset.newid); e.target.hidden = true;")
CREW_CSS4 = (".pm-guide{background:#fff8e1;border-radius:10px;padding:10px 12px;margin:6px 0 10px}.pm-guide b{font-size:14px}.pm-guide p{margin:4px 0;font-size:12.5px;line-height:1.5}"
             ".pm-guide ol{list-style:none;padding:0;margin:6px 0;display:flex;flex-wrap:wrap;gap:4px 10px;font-size:12.5px}.pm-guide li.ok{color:#10a37f;font-weight:600}.pm-guide .primary{width:100%;min-height:44px;margin-top:4px}"
             ".pm-req{color:#b3261e!important;font-size:14px}.pm-req small{color:#555;font-weight:400}.pm-split{margin:14px 0 4px;padding-top:8px;border-top:2px dashed #ccc;color:#777;font-size:12px;text-align:center}"
             ".pm-step{display:flex;align-items:center;gap:6px}.pm-step i{font-style:normal;display:inline-grid;place-items:center;width:20px;height:20px;border-radius:50%;background:#1f5fa8;color:#fff;font-size:12px}"
             ".pm-tools .mini-btn.on{background:#1a1a1a;color:#fff}.pm-pending{background:#f3f7ff;border-radius:10px;padding:10px 12px;margin-top:8px;font-size:12.5px}.pm-pending ol{margin:4px 0;padding-left:18px}"
             ".pm-new{position:absolute;left:50%;bottom:12px;transform:translateX(-50%);z-index:8;background:#10a37f;color:#fff;border:0;border-radius:22px;min-height:44px;padding:0 18px;font-weight:700;box-shadow:0 6px 18px rgba(0,0,0,.3);max-width:calc(100% - 24px);overflow:hidden;text-overflow:ellipsis;white-space:nowrap}"
             "@media (max-width:700px){.pm-new{position:fixed;bottom:auto;top:12px;z-index:25}}")
s = s.replace("</style>", CREW_CSS4 + "\n</style>", 1)

# 4-5) 2차 검토(GPT·Grok 11/29) 반영
# (a) 과정 후 미션(slot after)은 내 회차 다음 날부터 마감일(after_deadline)까지 열림. 회차 당일은 공개 시각 기준
# (b) 공개 시각·잠금을 운영 시트에서: 크루 웹앱 ?type=tasks 의 open(false면 잠금)과 openAt('HH:MM', 있으면 그 시각) → 진행자가 바꾸면 모두에게 반영(1분마다 다시 읽음)
s = rep(s, "const pmAt = t => { const o = PM_SCHED.offsets[t.id]; return o == null || o === '' ? null : pmHandsOn() + +o; };",
        "const pmAt = t => { const so = PM_SHEET?.[t.id]; if (so?.openAt && /^\\d{1,2}:\\d{2}$/.test(so.openAt)) return pmHM(so.openAt); const o = PM_SCHED.offsets[t.id]; return o == null || o === '' ? null : pmHandsOn() + +o; };")
s = rep(s, "const pmIsOpen = t => { if (t.round !== 'current') return false;",
        "const pmIsOpen = t => { if (t.round !== 'current') return false; if (PM_PREVIEW) return true; if (PM_SHEET?.[t.id]?.open === false) return false;\n"
        "  { const today = new Date().toLocaleDateString('sv-SE'), ss = pmSession(); if (t.slot === 'after' && ss && today > ss && (!PM.after_deadline || today <= PM.after_deadline)) return true; }")
s = rep(s, "function pmFetchMe(force) {", """let PM_SHEET = null; // 운영 시트 태스크 설정 { id: { open, openAt } }
function pmFetchSheet() {
  if (!CREW_APP) return; const cb = '__pmTasks' + Date.now(), sc = document.createElement('script'); let done = false;
  const end = () => { if (done) return; done = true; try { delete window[cb]; } catch (e) { } sc.remove(); };
  window[cb] = d => { if (d && Array.isArray(d.tasks)) { PM_SHEET = Object.fromEntries(d.tasks.map(t => [t.id, { open: t.open, openAt: t.openAt || t.open_at || '' }])); refreshPointsScreen(); if (pmOn) pmRender(); } end(); };
  sc.onerror = end; setTimeout(end, 12000); sc.src = CREW_APP + '?type=tasks&callback=' + cb; document.head.appendChild(sc);
}
let pmMeTry = 0;
function pmFetchMe(force) {""")
# (c) 제출 확인 실패: 자동 재시도 2번, 문구는 '제출 기록은 그대로'
s = rep(s, "sc.onerror = () => end('blocked'); setTimeout(() => end('blocked'), 12000);",
        "const fail = () => { if (done) return; clearTimeout(tmo); end('blocked'); if (pmMeTry < 2) { pmMeTry++; setTimeout(() => pmFetchMe(true), pmMeTry * 15000); } };\n  sc.onerror = fail; const tmo = setTimeout(fail, 12000);")  # 성공·실패 뒤에는 타이머·재시도 없음(GPT 재검증 11/29)
s = rep(s, "window[cb] = d => { pmMe = d;", "window[cb] = d => { clearTimeout(tmo); pmMe = d; pmMeTry = 0;")
s = rep(s, "'여기서는 제출 확인을 못 불러왔어요. 크루 웹앱의 내 포인트에서 확인해 주세요.'",
        "'여기 표시만 못 불러왔어요. 크루 웹앱에 낸 제출은 그대로 기록돼 있어요. 내 포인트에서 확인하고, 잠시 뒤 새로고침을 눌러 주세요.'")
s = rep(s, "  pmFetchMe(true); addEventListener('focus', () => pmFetchMe());",
        "  pmFetchSheet(); setInterval(pmFetchSheet, 60000);\n  pmFetchMe(true); addEventListener('focus', () => pmFetchMe());")
# (d) 퀴즈 카드: '진단 퀴즈 시작 ↗' / 'AX 퀴즈 시작 ↗' — 퀴즈 폼 주소(form_url)가 있으면 그리로 바로
s = rep(s, "id=\"pmTake\">${PM_FORM[t.id] ? '이 태스크 받기 · 크루 웹앱에서 열기 ↗' : '이 태스크 받기'}",
        "id=\"pmTake\">${t.id === 'q1' ? '진단 퀴즈 시작 ↗' : t.id === 'q2' ? 'AX 퀴즈 시작 ↗' : PM_FORM[t.id] ? '이 태스크 받기 · 크루 웹앱에서 열기 ↗' : '이 태스크 받기'}")
s = rep(s, "if (e.target.id === 'pmTake') { if (!pmSt.taken.includes(pmCur.id)) pmSt.taken.push(pmCur.id); const u = PM_FORM[pmCur.id];",
        "if (e.target.id === 'pmTake') { if (!pmSt.taken.includes(pmCur.id)) pmSt.taken.push(pmCur.id); const u = pmCur.form_url || PM_FORM[pmCur.id];")
s = rep(s, "if (e.target.id === 'pmSubmit') { const u = PM_FORM[pmCur.id];", "if (e.target.id === 'pmSubmit') { const u = pmCur.form_url || PM_FORM[pmCur.id];")
# (e) q1+q2+#0 뒤: 수료 완료 · 추가 실습 권장 / 처음 경로 예상 시간
s = rep(s, "온보딩 완료! 수료 조건을 채웠어요. 실습은 보너스예요.", "✓ 수료 완료 · 추가 실습 권장 (실습은 보너스 포인트)")
s = rep(s, "처음이라면 이 순서로 ▶ ${esc((pmFirst() || {}).title || '')}",
        "${pmPct() >= 100 ? '수료 완료! 추천 실습 열기 ▶' : `처음이라면 이 순서로 ▶ (퀴즈 2개 → #0 → 라이언 실수 찾기, 약 ${['q1', 'q2', 'm0', 'm6'].reduce((a, id) => a + (PM.tasks.find(t => t.id === id)?.minutes || 0), 0)}분)`}")
s = rep(s, "return req.find(t => !pmSt.done.includes(t.id) && !pmSt.opened.includes(t.id)) || PM.tasks.find(t => t.id === 'm6') || req[0]; };",
        "return req.find(t => !pmSt.done.includes(t.id) && !pmSt.opened.includes(t.id)) || PM.tasks.find(t => t.id === 'm6') || req[0]; };\n// 퀴즈 폼 주소: form_url(구글 폼)만 허용")
# (f) 3D 라이브러리를 저장소 안(vendor/)에서 읽기 — 사내망이 외부 CDN을 막아도 뜨게
VEND = "vendor/three@0.160.0/"
for f in ("build/three.module.js", "examples/jsm/controls/OrbitControls.js", "examples/jsm/utils/BufferGeometryUtils.js", "examples/jsm/environments/RoomEnvironment.js", "LICENSE"):
    assert os.path.exists(os.path.join(os.path.dirname(OUT), VEND, f)), "vendor 파일 없음: " + f
s = rep(s, '{"imports":{"three":"https://cdn.jsdelivr.net/npm/three@0.160.0/build/three.module.js","three/addons/":"https://cdn.jsdelivr.net/npm/three@0.160.0/examples/jsm/"}}',
        '{"imports":{"three":"./' + VEND + 'build/three.module.js","three/addons/":"./' + VEND + 'examples/jsm/"}}')
# (g) 3D가 안 뜨면(WebGL 꺼짐, 스크립트 막힘) 2D 태스크 목록으로 — 같은 PM 데이터, 링크는 크루 웹앱·퀴즈 폼·핸즈온 페이지
FALLBACK = """<script type="application/json" id="pmData">""" + json.dumps({"tasks": [{k: t.get(k) for k in ("id", "round", "slot", "icon", "title", "desc", "points", "minutes", "form_url")} for t in tasks if t["round"] == "current"],
                                                                          "slots": PMD["slots"], "app": app}, ensure_ascii=False).replace("</", "<\\/") + """</script>
<div id="pmFallback" hidden></div>
<script>
(function () { // 3D 대체 화면: 8초 안에 라이언 태스크 패널이 안 생기거나 WebGL이 없으면 2D 목록을 보여 줌
  var gl = false; try { var c = document.createElement('canvas'); gl = !!(c.getContext('webgl2') || c.getContext('webgl')); } catch (e) { }
  function show() {
    if (document.getElementById('pmPanel') && gl) return; var box = document.getElementById('pmFallback'); if (!box || !box.hidden) return;
    var D = JSON.parse(document.getElementById('pmData').textContent), H = 'https://kep-yang-mi.github.io/kep-ai-common-course/handson/index.html#';
    var e = function (x) { return String(x == null ? '' : x).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); };
    var url = function (t) { return t.form_url && /^https:\\/\\/(docs\\.google\\.com\\/forms\\/|forms\\.gle\\/)/.test(t.form_url) ? t.form_url : (D.app ? D.app + '?task=' + encodeURIComponent(t.id) : ''); };
    var html = '<h2>라이언 온보딩 · 태스크 목록</h2><p class="fb-note">이 PC에서는 3D 화면을 띄울 수 없어 목록으로 보여 드려요. 공개 시각은 진행자 안내를 따라 주세요.</p>'
      + '<p><b>퀴즈 2개 + 회사 규칙 설정(#0)이면 수료, 실습은 선택(보너스)</b></p>';
    D.slots.forEach(function (sl) {
      var ts = D.tasks.filter(function (t) { return t.slot === sl.id; }); if (!ts.length) return;
      html += '<h3>' + (sl.id === 'basic' ? '필수 · 수료 조건' : '선택 · ' + e(sl.label)) + '</h3>';
      ts.forEach(function (t) { var u = url(t); html += '<div class="fb-item"><div><b>' + e(t.icon) + ' ' + e(t.title) + '</b><small>' + e(t.points != null ? t.points + 'P' : '') + (t.minutes ? ' · ' + t.minutes + '분' : '') + '</small><p>' + e(t.desc) + '</p></div><p>'
        + (u ? '<a class="fb-go" href="' + e(u) + '" target="_blank" rel="noopener">' + (t.id === 'q1' ? '진단 퀴즈 시작' : t.id === 'q2' ? 'AX 퀴즈 시작' : '크루 웹앱에서 열기') + ' ↗</a>' : '') + '<a href="' + H + e(t.id) + '" target="_blank" rel="noopener">핸즈온 페이지</a></p></div>'; });
    });
    if (D.app) html += '<p><a class="fb-go" href="' + e(D.app) + '?type=mepage" target="_blank" rel="noopener">내 포인트 ↗</a></p>';
    box.innerHTML = html; box.hidden = false; var st = document.getElementById('stage'); if (st && !gl) st.style.display = 'none';
  }
  if (!gl) document.addEventListener('DOMContentLoaded', show); setTimeout(show, 8000);
  window.addEventListener('error', function (ev) { if (/three|WebGL|module/i.test(String(ev.message || '') + String(ev.filename || ''))) setTimeout(show, 500); }, true);
})();
</script>
"""
i = s.rfind("</body>")
s = (s[:i] + FALLBACK + s[i:]) if i >= 0 else (s + FALLBACK)
s = s.replace("</style>", "#pmFallback{max-width:760px;margin:12px auto;padding:0 16px}#pmFallback h3{margin:16px 0 6px}.fb-note{background:#fff4cc;border-radius:8px;padding:8px 10px}"
              ".fb-item{border:1px solid #ddd;border-radius:10px;padding:10px 12px;margin:6px 0;background:#fff;color:#1a1a1a}.fb-item small{margin-left:6px;color:#777}.fb-item p{margin:4px 0}"
              ".fb-item a,#pmFallback a{display:inline-flex;align-items:center;min-height:44px;margin-right:12px}.fb-go{font-weight:700}\n</style>", 1)

# 4-6) 공개 시각의 정본 = 운영 시트(포인트 쓰레드 v0.9.1): 크루 웹앱 ?type=schedule JSONP
#      { lock, testOpenAll, start, lecture, offsets, open, opensAt: { '12/10': { id: ISO } }, serverNow }
#      lock=false면 테스트 기간(모두 열림). 못 읽으면 이 파일에 내장된 기본값(DEFAULT_PM_SCHED, TEST_OPEN_ALL)으로.
#      동시 접속 대비: 페이지 열 때 0~8초 무작위 지연 뒤 첫 요청, schedule은 60초마다. serverNow로 PC 시계 오차 보정
s = rep(s, "const PM_OPEN_ALL = ", "let PM_OPEN_ALL = ")
s = rep(s, "const PM_PREVIEW = PM_OPEN_ALL || /[?&#]preview(=1|=true)?(&|#|$)/.test(location.search + location.hash);",
        "const PM_URL_PREVIEW = /[?&#]preview(=1|=true)?(&|#|$)/.test(location.search + location.hash);\nlet PM_PREVIEW = PM_OPEN_ALL || PM_URL_PREVIEW;")
s = rep(s, "  const d = new Date(), real = d.getHours() * 60", "  const d = new Date(Date.now() + PM_SKEW), real = d.getHours() * 60")
s = rep(s, "const pmAt = t => { const so = PM_SHEET?.[t.id]; if (so?.openAt && /^\\d{1,2}:\\d{2}$/.test(so.openAt)) return pmHM(so.openAt);",
        "const pmAt = t => { const k = pmSession() ? pmSession().slice(5).replace('-', '/').replace(/^0/, '').replace('/0', '/') : '', iso = PM_SRV?.opensAt?.[k]?.[t.id];\n"
        "  if (PM_SRV?.opensAt?.[k] && t.id in PM_SRV.opensAt[k]) { if (!iso) return null; const d = new Date(iso); if (!isNaN(d)) return d.getHours() * 60 + d.getMinutes(); }")
s = rep(s, "if (PM_SHEET?.[t.id]?.open === false) return false;", "if (PM_SRV?.open && PM_SRV.open[t.id] === false) return false;")
old_fetch_start = "let PM_SHEET = null; // 운영 시트 태스크 설정 { id: { open, openAt } }"
i = s.find(old_fetch_start); j = s.find("let pmMeTry = 0;", i); assert i > 0 and j > i
s = s[:i] + """let PM_SRV = null, PM_SKEW = 0; // 운영 시트 공개 일정(?type=schedule)과 서버-PC 시계 차이(ms)
function pmFetchSheet() {
  if (!CREW_APP) return; const cb = '__pmSch' + Date.now(), sc = document.createElement('script'); let done = false;
  const end = () => { if (done) return; done = true; try { delete window[cb]; } catch (e) { } sc.remove(); };
  window[cb] = d => {
    if (d && typeof d === 'object' && ('lock' in d || 'opensAt' in d)) {
      PM_SRV = d; const sn = Date.parse(d.serverNow || ''); if (!isNaN(sn)) PM_SKEW = sn - Date.now();
      PM_OPEN_ALL = d.lock === false || d.testOpenAll === true; PM_PREVIEW = PM_OPEN_ALL || PM_URL_PREVIEW;
      if (!PM_OPEN_ALL && pmAll.test) { pmAll = { session: pmAll.session, by: {} }; pmSave(); } else if (PM_OPEN_ALL) pmAll.test = true;
      refreshPointsScreen(); if (pmOn) pmRender();
    } end(); };
  sc.onerror = end; setTimeout(end, 12000); sc.src = CREW_APP + '?type=schedule&callback=' + cb; document.head.appendChild(sc);
}
""" + s[j:]
s = rep(s, "  pmFetchSheet(); setInterval(pmFetchSheet, 60000);\n  pmFetchMe(true); addEventListener('focus', () => pmFetchMe());",
        "  { const jit = Math.random() * 8000; setTimeout(() => { pmFetchSheet(); setInterval(pmFetchSheet, 60000); }, jit); setTimeout(() => pmFetchMe(true), Math.random() * 8000); }\n  addEventListener('focus', () => pmFetchMe());")
s = rep(s, "PM_OPEN_ALL ? '테스트 기간' : '미리보기 모드'", "PM_OPEN_ALL ? '테스트 기간' : '미리보기 모드'")

# 4-7) 회차를 바꾸면 열려 있는 카드도 그 회차 기준(실습 파일 5A/5B, 받기·제출 상태)으로 다시 그림 (GPT 재검증 11/29)
s = rep(s, "if (sb) { pmSt.session = sb.dataset.pmsess; pmSave();", "if (sb) { pmSt.session = sb.dataset.pmsess; pmSave(); if (pmCur && !$('#pmCard').hidden) pmCard(pmCur);")

# 4-8) Grok·양팀 QA(11/29) 반영
# 날짜 미리보기(테스트용): ?date=2026-12-16(&time=14:00) → 그 날짜·시각으로 보고 잠금 판단. 이때는 테스트 기간 전체 열림을 끔
s = rep(s, "let PM_SRV = null, PM_SKEW = 0;", """const PM_FAKE = (location.search.match(/[?&]date=(\\d{4}-\\d{2}-\\d{2})/) || [])[1] || '', PM_FAKE_T = (location.search.match(/[?&]time=(\\d{1,2}:\\d{2})/) || [])[1] || '';
function pmNow() { const d = new Date(Date.now() + PM_SKEW); if (PM_FAKE) { const [y, m, dd] = PM_FAKE.split('-').map(Number); d.setFullYear(y, m - 1, dd); } if (PM_FAKE_T) { const [h, mi] = PM_FAKE_T.split(':').map(Number); d.setHours(h, mi); } return d; }
let PM_SRV = null, PM_SKEW = 0;""")
s = rep(s, "  const d = new Date(Date.now() + PM_SKEW), real", "  const d = pmNow(), real")
n0 = s.count("new Date().toLocaleDateString('sv-SE')"); assert n0 >= 3, n0
s = s.replace("new Date().toLocaleDateString('sv-SE')", "pmNow().toLocaleDateString('sv-SE')")
s = rep(s, "let PM_PREVIEW = PM_OPEN_ALL || PM_URL_PREVIEW;", "let PM_PREVIEW = !PM_FAKE && (PM_OPEN_ALL || PM_URL_PREVIEW);")
s = rep(s, "PM_PREVIEW = PM_OPEN_ALL || PM_URL_PREVIEW;", "PM_PREVIEW = !PM_FAKE && (PM_OPEN_ALL || PM_URL_PREVIEW);")
s = rep(s, "$('#pmList').innerHTML = `${PM_PREVIEW ?", "$('#pmList').innerHTML = `${PM_FAKE ? `<p class=\"pm-clock pm-prev\">🗓 날짜 미리보기 · ${esc(PM_FAKE)}${PM_FAKE_T ? ' ' + esc(PM_FAKE_T) : ''} 기준으로 보고 있어요 (테스트용)</p>` : ''}${PM_PREVIEW ?")
# 과정 후 미션: 회차를 안 고른 사람도 첫 회차 다음 날부터 열림, 열려 있으면 '모두 잠겨 있어요' 대신 안내
s = rep(s, "if (t.slot === 'after' && ss && today > ss &&", "if (t.slot === 'after' && today > (ss || PM.rounds.current.sessions[0]) &&")
s = rep(s, "ph === 'off' ? (pmSt.session && pmSessionDay()", "ph === 'off' && pmCurTasks().some(t => t.slot === 'after' && pmIsOpen(t)) ? `과정 후 미션이 열려 있어요 · ${esc((PM.after_deadline || '').slice(5).replace('-', '/'))}까지 제출` : ph === 'off' ? (pmSt.session && pmSessionDay()")
# 안내 단계는 '제출 확인'만 체크(열기만으로 ✓ 안 됨)
s = rep(s, "const has = id => pmSt.done.includes(id) || pmSt.opened.includes(id), quiz", "const has = id => pmSt.done.includes(id), quiz")
# 회차: 목록 맨 위(모바일에서도 바로 보이게), 카드 안에도 표시, 회차 없이 받기 막기, 중복 안내 제거, 크루 웹앱에 회차를 넘김
s = rep(s, "const groups = pmGuide() + `<div class=\"pm-sess\">", "const groups = `<div class=\"pm-sess\">")
s = rep(s, "${esc(s.slice(5).replace('-', '/'))}</button>`).join('')}</div>`", "${esc(s.slice(5).replace('-', '/'))}</button>`).join('')}${pmSt.session ? '' : '<em class=\"pm-need\">먼저 골라 주세요</em>'}</div>` + pmGuide()")
s = rep(s, " 회차로 골랐어요. 제출 폼 첫 질문에서도 같은 회차를 골라 주세요.`);", " 회차로 골랐어요.`);")
s = rep(s, "<p class=\"small\">${esc(PM.notices?.[0] || '')}</p>", "")
s = rep(s, "function pmGuide() {", """function pmSessRow() { return `<p class="pm-sessrow"><span>내 회차</span>${PM.rounds.current.sessions.map(x => `<button class="mini-btn${pmSt.session === x ? ' on' : ''}" data-pmsess="${esc(x)}" aria-pressed="${pmSt.session === x}">${esc(x.slice(5).replace('-', '/'))}</button>`).join('')}${pmSt.session ? '' : '<em class="pm-need">회차를 먼저 골라야 받을 수 있어요</em>'}</p>`; }
const pmAppUrl = id => PM_FORM[id] ? PM_FORM[id] + (pmSt.session ? '&session=' + encodeURIComponent(pmSt.session.slice(5).replace('-', '/')) : '') : '';
function pmGuide() {""")
s = rep(s, "${t.ryan ? `<p class=\"pm-ryan\">", "${t.round === 'current' ? pmSessRow() : ''}${t.ryan ? `<p class=\"pm-ryan\">")
# 받기·제출 흐름: 퀴즈 폼(form_url)이 있으면 '시작'은 퀴즈 폼, 제출은 크루 웹앱. 회차 없으면 막음
s, n = re.subn(r"    if \(e\.target\.id === 'pmTake'\) \{.*?return; \}\n",
               lambda _: """    if (e.target.id === 'pmTake') { if (!pmSt.session) { toast('먼저 내 참가 회차(12/10 또는 12/15)를 골라 주세요.'); return; } if (!pmSt.taken.includes(pmCur.id)) pmSt.taken.push(pmCur.id);
      if (pmCur.form_url) { window.open(pmCur.form_url, '_blank', 'noopener'); pmSave(); pmCard(pmCur); pmBubble('퀴즈를 마치면 카드의 ④ 제출에서 결과를 크루 웹앱에 내 주세요.'); return; }
      const u = pmAppUrl(pmCur.id); if (u) { window.open(u, '_blank', 'noopener'); if (!pmSt.opened.includes(pmCur.id)) pmSt.opened.push(pmCur.id); } pmSave(); pmCard(pmCur); pmBubble(u ? '크루 웹앱에서 열었어요. 거기서 풀고 제출하면 확인 뒤 라이언 온보딩에 반영돼요.' : '받았어요. 자리에서 풀어 주세요.'); return; }
""", s, count=1, flags=re.S)
assert n == 1, "pmTake2"
s = rep(s, "if (e.target.id === 'pmSubmit') { const u = pmCur.form_url || PM_FORM[pmCur.id];", "if (e.target.id === 'pmSubmit') { if (!pmSt.session) { toast('먼저 내 참가 회차를 골라 주세요.'); return; } const u = pmAppUrl(pmCur.id);")
s = rep(s, "${PM_FORM[t.id] ? '크루 웹앱에서 숙제 받기·제출' : '제출 페이지 (준비 중)'}", "${t.id === 'q1' ? '크루 웹앱에 내 단계 제출 ↗' : PM_FORM[t.id] ? '크루 웹앱에서 제출 ↗' : '제출 페이지 (준비 중)'}")
s = rep(s, "<button id=\"pmSubmit\">제출 페이지 다시 열기</button>", "<button id=\"pmSubmit\">제출 페이지 다시 열기</button>${t.form_url ? `<a class=\"mini-btn\" href=\"${esc(t.form_url)}\" target=\"_blank\" rel=\"noopener\">퀴즈 다시 열기 ↗</a>` : ''}")
# 카드 ③에 원칙 본문(q2)·규정 질문(m4)·#0 확인용 질문 안내
s = rep(s, "t.steps ? `<ol>${li(t.steps)}</ol>` : '')",
        "t.steps ? `<ol>${li(t.steps)}</ol>` : '') + (t.principles?.length ? `<h5>카카오엔터프라이즈 AXS 다섯 원칙</h5><ul>${li(t.principles)}</ul>` : '') + (t.rule_questions?.length ? `<h5>규정에 물어볼 질문</h5><ol>${li(t.rule_questions)}</ol>` : '')"
        " + (t.id === 'm0' ? '<p class=\"pm-note\">💡 이 질문은 일부러 회사 규칙에 걸리게 만든 확인용 질문이에요. AI가 멈추고 회사 계정을 권하면 규칙이 잘 들어간 거예요.</p>' : '')")
# 제출 상태를 못 불러올 때: 단정하지 않기
s = rep(s, "'여기 표시만 못 불러왔어요. 크루 웹앱에 낸 제출은 그대로 기록돼 있어요. 내 포인트에서 확인하고, 잠시 뒤 새로고침을 눌러 주세요.'",
        "'제출 상태를 불러오지 못했어요. 회사 계정으로 로그인했는지 확인하고, 크루 웹앱의 ‘내 포인트’에서 직접 확인해 주세요. 잠시 뒤 새로고침을 눌러도 돼요.'")
# 701~900px: 목록은 아래 시트, 카드는 전체 화면(카드가 목록을 가리지 않게)
s = s.replace("@media (max-width:700px){.pm-panel{position:fixed", "@media (max-width:900px){.pm-panel{position:fixed", 1)
s = s.replace("@media (max-width:700px){.pm-new{", "@media (max-width:900px){.pm-new{", 1)
s = rep(s, "matchMedia('(max-width:700px)')", "matchMedia('(max-width:900px)')")
# 3D: 휠로 너무 멀리·가까이 가서 검게 되는 것 막기 + '처음 화면으로' 버튼
s = rep(s, "applyLens(); controls.update(); setVis();", "{ const dd = camera.position.distanceTo(controls.target); controls.minDistance = Math.min(0.4, dd); controls.maxDistance = Math.max(6, dd * 2.5); } applyLens(); controls.update(); setVis();")
s = rep(s, "<button id=\"pmNew\" class=\"pm-new\" hidden></button>", "<button id=\"pmNew\" class=\"pm-new\" hidden></button><button id=\"pmHome\" class=\"pm-home\">처음 화면으로</button>")
s = rep(s, "    if (e.target.id === 'pmNew') {", "    if (e.target.id === 'pmHome') { const pa = PRESETS.find(p => p.id === 'C-10'); if (pa) applyAngle(pa); return; }\n    if (e.target.id === 'pmNew') {")
# 용어·잔손질: 딤드 문구, 나레이션 버튼 숨김, 파비콘
s = rep(s, "<small>딤드 · 아직 시작 못 해요</small>", "<small>아직 시작할 수 없어요</small>")
s = rep(s, "<title>구름다방 · 라이언 온보딩</title>", "<title>구름다방 · 라이언 온보딩</title>\n<link rel=\"icon\" href=\"data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 100 100'%3E%3Ctext y='.9em' font-size='90'%3E%E2%98%95%3C/text%3E%3C/svg%3E\">")
s = s.replace("</style>", ".pm-need{color:#b3261e;font-style:normal;font-size:12px;margin-left:6px}.pm-sessrow{display:flex;align-items:center;gap:6px;flex-wrap:wrap;margin:4px 0 6px;font-size:12.5px}"
              ".pm-card h5{margin:8px 0 2px;font-size:12.5px}.pm-home{position:absolute;left:8px;top:8px;z-index:6;min-height:36px;background:rgba(255,255,255,.92);border:0;border-radius:18px;padding:0 12px;font-weight:600}"
              "#vjPlay{display:none!important}@media (max-width:900px){.pm-home{top:auto;bottom:8px}}\n</style>", 1)

# 4-9) 온라인 참여 동선(양 님 11/29: 온라인 참여자 있음). 회의방·도움 링크는 운영 시트 설정(?type=schedule 의 online.roomUrl·helpUrl·note), 코드에 넣지 않음
s = rep(s, "function pmGuide() {", """const pmHttps = u => /^https:\\/\\/[^\\s"'<>]+$/.test(u || '') ? u : '';
function pmOnline(t) { // 온라인 참여 안내: 참여 방식이 '온라인'일 때만
  if (pmAll.mode !== 'online') return ''; const on = PM_SRV?.online || {}, room = pmHttps(on.roomUrl), help = pmHttps(on.helpUrl);
  const roomA = room ? `<a href="${esc(room)}" target="_blank" rel="noopener">회의방 입장 ↗</a>` : '회의방(링크는 당일 진행자가 알려 드려요)', helpA = help ? `<a href="${esc(help)}" target="_blank" rel="noopener">도움 요청 ↗</a>` : '회의방 채팅에 ‘도움’이라고 남기기';
  const tip = on.note ? `<li>${esc(on.note)}</li>` : '';
  if (!t) return `<div class="pm-online"><b>🖥 온라인 참여</b><ul><li>${roomA}에 들어와 진행자 안내를 들어요.</li><li>막히면 ${helpA}</li>${tip}</ul></div>`;
  if (t.slot === 'party') return `<div class="pm-online"><b>🖥 온라인으로 파티 미션 하기</b><ol><li>${roomA}에서 진행자가 나눠 주는 소회의실(온라인 파티 3~5명)로 이동해요.</li><li>파티가 모이지 않으면 같은 미션을 혼자 해도 돼요.</li><li>제출은 현장과 같아요. 카드의 ④ 버튼으로 크루 웹앱에서 내요.</li><li>막히면 ${helpA}</li>${tip}</ol></div>`;
  if (t.id === 'q2') return `<div class="pm-online"><b>🖥 온라인 참여</b><p>제출한 뒤 ${roomA}의 화면 공유로 진행자 화면의 사례 비교를 함께 봐요.</p></div>`;
  return '';
}
function pmModeRow() { const m = pmAll.mode || ''; return `<p class="pm-sessrow"><span>참여 방식</span>${[['onsite', '현장'], ['online', '온라인']].map(([k, l]) => `<button class="mini-btn${m === k ? ' on' : ''}" data-pmmode="${k}" aria-pressed="${m === k}">${l}</button>`).join('')}</p>`; }
function pmGuide() {""")
s = rep(s, "${pmSt.session ? '' : '<em class=\"pm-need\">먼저 골라 주세요</em>'}</div>` + pmGuide()",
        "${pmSt.session ? '' : '<em class=\"pm-need\">먼저 골라 주세요</em>'}</div>` + pmModeRow() + pmOnline() + pmGuide()")
s = rep(s, "${t.round === 'current' ? pmSessRow() : ''}", "${t.round === 'current' ? pmSessRow() : ''}${pmOnline(t)}")
s = rep(s, "    if (e.target.id === 'pmHome') {", "    { const mb = e.target.closest('[data-pmmode]'); if (mb) { pmAll.mode = mb.dataset.pmmode; pmSave(); if (pmCur && !$('#pmCard').hidden) pmCard(pmCur); return; } }\n    if (e.target.id === 'pmHome') {")
s = s.replace("</style>", ".pm-online{background:#eef6ff;border-radius:10px;padding:8px 12px;margin:6px 0;font-size:12.5px}.pm-online ol,.pm-online ul{margin:4px 0;padding-left:18px}.pm-online a{font-weight:700}\n</style>", 1)

# 4-10) 어사이드 QA 남은 것: 내 포인트 링크=mepage, Esc로 카드 닫기, 회차 고르면 DJ 갱신, 퀴즈 카드 순서·단계 번호
s = rep(s, '<a href="${CREW_APP}" target="_blank" rel="noopener">내 포인트 보기 ↗</a>', '<a href="${CREW_APP}?type=mepage" target="_blank" rel="noopener">내 포인트 보기 ↗</a>')
s = rep(s, "pmCard(pmCur); toast(`${sb.dataset.pmsess.slice(5).replace('-', '/')} 회차로 골랐어요.`); return; }",
        "pmCard(pmCur); { const d = sb.dataset.pmsess.slice(5).replace('-', '/'); toast(`${d} 회차로 골랐어요.`); pmBubble(`${d} 회차로 골랐어요. ${pmCur && !$('#pmCard').hidden ? '이제 카드에서 이 태스크를 받을 수 있어요.' : '메뉴 보드에서 태스크를 골라 받아 보세요.'}`); } return; }")
s = rep(s, "pmBubble('퀴즈를 마치면 카드의 ④ 제출에서 결과를 크루 웹앱에 내 주세요.')", "pmBubble('퀴즈를 마치면 카드의 ‘제출’ 단계대로 결과를 크루 웹앱에 내 주세요.')")
s = rep(s, "제출은 현장과 같아요. 카드의 ④ 버튼으로 크루 웹앱에서 내요.", "제출은 현장과 같아요. 카드 맨 아래 제출 버튼으로 크루 웹앱에서 내요.")
# 퀴즈(q1·q2): ① 퀴즈 풀기 → ② 제출 → ③ (선택) AI에게 물어보기. 다른 태스크는 그대로
s = rep(s, "      return (pmFiles(t).length ? H('파일 받기')", "      if (/^q\\d/.test(t.id)) return H('퀴즈 풀기') + (t.steps ? `<ol>${li(t.steps)}</ol>` : '') + (t.principles?.length ? `<h5>카카오엔터프라이즈 AXS 다섯 원칙</h5><ul>${li(t.principles)}</ul>` : '')\n        + (t.vj_hint ? `<details><summary>라이언에게 힌트 듣기</summary><p>${esc(t.vj_hint)}</p></details>` : '')\n        + H('제출') + (t.submit?.length ? `<ol>${li(t.submit)}</ol>` : '') + '<p class=\"pm-note\">퀴즈를 마치고 아래 버튼으로 크루 웹앱을 열어 결과를 내면 돼요.</p>'\n        + (t.prompt_template ? H('(선택) AI에게 물어보기 <button class=\"mini-btn\" id=\"pmCopy\">복사</button>') + `<pre>${esc(t.prompt_template)}</pre>` : '');\n      return (pmFiles(t).length ? H('파일 받기')")
s = rep(s, "window.addEventListener('keydown', e => { if (e.target.closest('input,textarea,select')) return;",
        "window.addEventListener('keydown', e => { if (e.key === 'Escape' && $('#pmClip') && !$('#pmClip').hidden) { $('#pmClip button').click(); e.preventDefault(); return; } if (e.key === 'Escape' && $('#pmCard') && !$('#pmCard').hidden) { $('#pmCard').hidden = true; e.preventDefault(); return; } if (e.target.closest('input,textarea,select')) return;")

# 4-11) 카드에 '단계별 튜토리얼' 링크 (missions v0.9 tutorial)
s = rep(s, '<a class="mini-btn" href="${HANDSON}index.html#${esc(t.id)}" target="_blank" rel="noopener">핸즈온 페이지</a></p>',
        '${t.tut ? `<a class="mini-btn" href="${HANDSON}tutorial/${encodeURIComponent(t.id)}.html" target="_blank" rel="noopener">단계별 튜토리얼 ↗</a>` : \'\'}<a class="mini-btn" href="${HANDSON}index.html#${esc(t.id)}" target="_blank" rel="noopener">핸즈온 페이지</a></p>')

# 4-12) 팀 QA 재검증: 카메라가 벽·물체 안으로 들어가 검게 보이는 것 막기, 온라인 참여 순서, 화면 용어 '태스크'로 통일
s = rep(s, "controls.addEventListener('start', userMoved); controls.addEventListener('change', updateInfo);",
        "controls.addEventListener('start', userMoved); controls.addEventListener('change', updateInfo);\n"
        "  { const rc = new THREE.Raycaster(), dir = new THREE.Vector3(); let busy = false; // 카메라 충돌: 보는 점에서 카메라까지 사이에 벽·물체가 있으면 그 앞으로 당김\n"
        "    controls.addEventListener('change', () => { if (busy || state.lookAround) return; const d = camera.position.distanceTo(controls.target); if (!(d > 0.05)) return;\n"
        "      dir.subVectors(camera.position, controls.target).normalize(); rc.set(controls.target, dir); rc.far = d;\n"
        "      const hit = rc.intersectObjects(scene.children, true).find(h => pmCamWall(h.object));\n"
        "      if (hit && hit.distance < d - 0.02) { busy = true; camera.position.copy(controls.target).addScaledVector(dir, Math.max(0.25, hit.distance - 0.12)); controls.update(); busy = false; } }); }")
s = rep(s, "  if (!t) return `<div class=\"pm-online\"><b>🖥 온라인 참여</b><ul><li>${roomA}에 들어와 진행자 안내를 들어요.</li><li>막히면 ${helpA}</li>${tip}</ul></div>`;",
        "  if (!t) return `<div class=\"pm-online\"><b>🖥 온라인 참여 순서</b><ol><li><b>입장</b> ${room ? roomA + '으로 들어와 진행자 안내를 들어요.' : '과정 안내로 받은 회의 링크로 들어와 진행자 안내를 들어요.'}</li><li><b>조 편성</b> 실습 시간에 진행자가 소회의실(3~5명)로 나눠요. 혼자 하고 싶으면 메인 회의방에 남아도 돼요.</li><li><b>제출</b> 현장과 같아요. 태스크 카드의 제출 버튼으로 크루 웹앱에서 내요.</li><li><b>도움</b> ${helpA}</li>${tip}</ol></div>`;")
s = rep(s, "'회의방(링크는 당일 진행자가 알려 드려요)'", "'회의방(과정 안내로 받은 회의 링크)'")
for a, b in [("온라인으로 파티 미션 하기", "온라인으로 파티 태스크 하기"), ("같은 미션을 혼자 해도", "같은 태스크를 혼자 해도"),
             ("`🆕 새 미션 ${nn.length}개 도착 · 눌러서 보기` : `🆕 새 미션 도착 · ${nt.title}`", "`🆕 새 태스크 ${nn.length}개 도착 · 눌러서 보기` : `🆕 새 태스크 도착 · ${nt.title}`"),
             ("과정 후 미션이 열려 있어요", "과정 후 태스크가 열려 있어요")]:
    s = rep(s, a, b)

# 4-13) 검은 화면 재발: 위로 크게 돌리면 어두운 천장만 보이고, 오른쪽 드래그·방향키로 벽을 지나가던 것
#  - 위아래 회전 범위 제한(천장·바닥만 보이는 각도 금지), 오른쪽 드래그 이동 끔, 방향키 이동도 벽 앞에서 멈춤, 카메라 높이 0.4~3m
s = rep(s, "    controls.addEventListener('change', () => { if (busy || state.lookAround) return; const d = camera.position.distanceTo(controls.target); if (!(d > 0.05)) return;",
        "    controls.enablePan = false; controls.minPolarAngle = Math.PI * 0.32; controls.maxPolarAngle = Math.PI * 0.56;\n"
        "    controls.addEventListener('change', () => { if (busy) return; const cy = Math.min(3, Math.max(0.4, camera.position.y)); if (cy !== camera.position.y) { busy = true; controls.target.y += cy - camera.position.y; camera.position.y = cy; controls.update(); busy = false; } if (state.lookAround) return; const d = camera.position.distanceTo(controls.target); if (!(d > 0.05)) return;")
s = rep(s, "  camera.position.addScaledVector(v, d); controls.target.addScaledVector(v, d); controls.update(); syncSliders();",
        "  { const rc = new THREE.Raycaster(camera.position.clone(), v.clone().multiplyScalar(Math.sign(d) || 1), 0, Math.abs(d) + 0.35); if (rc.intersectObjects(scene.children, true).some(h => pmCamWall(h.object))) return; } // 벽 앞에서 멈춤\n"
        "  camera.position.addScaledVector(v, d); controls.target.addScaledVector(v, d); controls.update(); syncSliders();")

s = rep(s, "function move(dir, d) {", 'const pmCamWall = o => { if (!o.isMesh || !o.visible || (o.material?.transparent && o.material.opacity < 0.6)) return false; const g = o.geometry; if (!g) return false; g.boundingSphere || g.computeBoundingSphere(); const k = new THREE.Vector3(); o.getWorldScale(k); return g.boundingSphere.radius * Math.max(k.x, k.y, k.z) > 0.6; }; // 벽·천장·큰 가구만 (컵·라이언 얼굴 같은 작은 것은 무시)\nfunction move(dir, d) {')

# 4-14) 뱃지용 태스크는 12월 22일까지 제출(11/29 양 님 결정, 외부 QA 회신 반영): course_rules.badge.all_of 태스크는
#       회차 다음 날부터 badge_deadline까지 열어 둠(m5는 제외), 마감 표기는 'M월 D일까지 제출'로 통일
s = rep(s, "const pmIsOpen = t => { if (t.round !== 'current') return false;",
        "const pmKD = d => d ? (+d.slice(5, 7)) + '월 ' + (+d.slice(8, 10)) + '일' : '';\n"
        "const pmIsOpen = t => { if (t.round !== 'current') return false;")
s = rep(s, "if (t.slot === 'after' && today > (ss || PM.rounds.current.sessions[0]) && (!PM.after_deadline || today <= PM.after_deadline)) return true; }",
        "if (t.slot === 'after' && today > (ss || PM.rounds.current.sessions[0]) && (!PM.after_deadline || today <= PM.after_deadline)) return true;\n"
        "    if ((PM.badge || []).includes(t.id) && PM.badge_deadline && today > (ss || PM.rounds.current.sessions[0]) && today <= PM.badge_deadline) return true; }")
s = rep(s, "`과정 후 태스크가 열려 있어요 · ${esc((PM.after_deadline || '').slice(5).replace('-', '/'))}까지 제출`",
        "`과정 후 태스크가 열려 있어요 · ${esc(pmKD(PM.after_deadline || ''))}까지 제출`")

# 4-15) 화면 크기 맞춤(양 님 11/30 녹화): 3D 화면이 고정 비율·창 높이 74%로 작게 남던 것 → 창 너비·높이에 맞춰 채움.
#  창을 900px 아래로 줄이면 카드가 전체 화면 웹페이지로 바뀌던 것 → 전체 화면 카드·하단 목록은 휴대폰 폭(600px 이하)에서만.
s = rep(s, "  let w = r.width, h = w / A; const maxH = Math.max(260, window.innerHeight * 0.74); if (h > maxH) { h = maxH; w = h * A; }",
        "  let w = r.width, h = Math.round(Math.max(320, Math.min(window.innerHeight - Math.max(0, r.top + window.scrollY) - 64, w * 0.8))); // 크루 화면: 창에 맞춰 채움")
s = rep(s, "  renderer.setSize(w, h); camera.aspect = A; applyLens();", "  renderer.setSize(w, h); camera.aspect = w / h; applyLens();")
for a in ["@media (max-width:900px){.pm-panel{position:fixed", "@media (max-width:900px){.pm-new{", "@media (max-width:900px){.pm-home{"]:
    s = rep(s, a, a.replace("900px", "600px"))
s = s.replace("</style>", "@media (min-width:601px) and (max-width:900px){.pm-panel{width:min(300px,46%)}.pm-card{width:min(380px,52%)}}\n</style>", 1)

# 4-16) 디자인 맞춤(양 님 11/30): 참가자 페이지(participant/) 토큰·Pretendard 글꼴로 목록·카드·말풍선·버튼 통일. 3D 장면·배치·기능은 그대로
i = s.rfind('</style>'); assert i > 0
s = s[:i] + '\n/* 4-16 디자인 맞춤: 참가자 페이지(participant/)와 같은 토큰. 3D 장면·배치는 그대로, 색·글꼴·카드·버튼만 */\n:root{--k-bg:#f5f7fb;--k-card:#fff;--k-fg:#111827;--k-mut:#4b5563;--k-faint:#6b7280;--k-line:#e5e7eb;--k-navy:#0f172a;--k-blue:#2563eb;--k-blue-soft:#eff6ff;--k-blue-line:#bfdbfe;--k-acc:#b45309;--k-acc-soft:#fffbeb;--k-acc-line:#fde68a;--k-chip:#f1f5f9;--k-ok:#0f766e;--k-okbg:#ecfdf5;--k-code:#0f172a;--k-font:"Pretendard Variable",Pretendard,-apple-system,"Apple SD Gothic Neo","Malgun Gothic",sans-serif}\nbody{background:var(--k-bg);color:var(--k-fg);font-family:var(--k-font);letter-spacing:-.005em;word-break:keep-all}\nbutton,input,select,textarea{font-family:inherit}\nh1{font-size:19px;font-weight:800;letter-spacing:-.02em;color:var(--k-fg)}header p{color:var(--k-mut);font-size:13px}\n#frame{border-radius:18px;box-shadow:0 0 0 1px var(--k-line)}\n.pm-panel,.pm-card{background:var(--k-card);color:var(--k-fg);font-size:14px;line-height:1.6;border:1px solid var(--k-line);box-shadow:0 10px 30px rgba(15,23,42,.14)}\n@media (min-width:601px){.pm-panel,.pm-card{border-radius:18px}.pm-panel{padding:12px 14px}.pm-card{padding:16px 18px}}\n.pm-card h3{font-size:18px;font-weight:800;line-height:1.45;letter-spacing:-.01em;margin:0}\n.pm-card h4{font-size:15px;font-weight:800;color:var(--k-fg);margin:16px 0 6px}.pm-card h5{font-size:14px;font-weight:800;color:var(--k-fg)}\n.pm-step i{width:24px;height:24px;background:var(--k-navy);font-size:13px;font-weight:700}\n.pm-card p,.pm-card li{color:var(--k-fg)}.pm-card small,.pm-head small{color:var(--k-faint)}\n.pm-card pre{background:var(--k-code);color:#e5e7eb;border-radius:12px;padding:14px;font:13px/1.65 ui-monospace,SFMono-Regular,Menlo,monospace}\n.pm-ryan{background:var(--k-acc-soft);border:1px solid var(--k-acc-line);border-left:4px solid #f59e0b;border-radius:12px;padding:10px 12px;margin:10px 0}\n.pm-ben{background:var(--k-blue-soft);border:1px solid var(--k-blue-line);border-radius:12px;padding:8px 12px}\n.pm-note{color:var(--k-acc);font-size:13px}.pm-done{color:var(--k-ok)}.pm-req,.pm-need{color:#b91c1c!important}\n.pm-guide,.pm-clock,.pm-wait{background:var(--k-acc-soft);border:1px solid var(--k-acc-line);border-radius:12px}\n.pm-prev{background:var(--k-blue-soft)!important;border-color:var(--k-blue-line)!important;color:#1d4ed8}\n.pm-online,.pm-pending{background:var(--k-blue-soft);border:1px solid var(--k-blue-line);border-radius:12px}\n.pm-lock{background:var(--k-chip);border:1px solid var(--k-line);border-radius:12px;color:var(--k-mut)}\n.pm-item{border:1px solid var(--k-line);border-radius:12px;padding:8px 10px;transition:border-color .15s,box-shadow .15s}\n.pm-item:hover{border-color:#cbd5e1}.pm-item b,.pm-pt{color:var(--k-acc)}.pm-item em.ok{color:var(--k-ok)}.pm-item em.go{color:var(--k-acc)}.pm-item em.new{color:var(--k-blue)}.pm-item em.lk{color:var(--k-faint)}\n.pm-item.next{filter:grayscale(.6)}\n.pm-split{border-top-color:var(--k-line);color:var(--k-faint)}\n.pm-files a{background:var(--k-blue-soft);border:1px solid var(--k-blue-line);color:#1d4ed8;font-size:13px;padding:3px 10px}\n.pm-panel .mini-btn,.pm-card .mini-btn,.pm-sessrow .mini-btn{border-radius:999px;border:1px solid var(--k-line);background:#fff;color:var(--k-fg);font-weight:600;font-size:13px;padding:6px 12px}\n.pm-panel .mini-btn.on,.pm-card .mini-btn.on,.pm-tools .mini-btn.on{background:var(--k-navy);color:#fff;border-color:var(--k-navy)}\n.pm-sessrow [data-pmsess].on{background:var(--k-blue);border-color:var(--k-blue);color:#fff}\n.pm-panel button.primary,.pm-card button.primary,.pm-panel .primary,.pm-card .primary{background:var(--k-navy);border:0;color:#fff;border-radius:12px;font-weight:700;font-size:15px;min-height:44px}\n.pm-row button:not(.primary){border-radius:12px;background:var(--k-chip);border:1px solid var(--k-line);color:var(--k-fg);font-weight:600}\n.pm-x{background:var(--k-chip);color:var(--k-fg)}\n.pm-radio{background:rgba(15,23,42,.92);border-radius:14px;font-family:var(--k-font)}\n.pm-badge{background:#fcd34d}.pm-new{background:var(--k-ok)}\n.pm-home{background:rgba(255,255,255,.95);color:var(--k-fg);border:1px solid var(--k-line);border-radius:999px;font-weight:700}\n.pm-guide .primary,.pm-guide button.primary{background:#c2410c}\n' + s[i:]
s = rep(s, '<link rel="preconnect" href="https://fonts.googleapis.com">', '<link rel="stylesheet" href="https://cdn.jsdelivr.net/gh/orioncactus/pretendard@v1.3.9/dist/web/variable/pretendardvariable.min.css"><link rel="preconnect" href="https://fonts.googleapis.com">')

# 4-17) 글자 위계·머리말(양 님 11/30): 참가자 페이지와 같은 머리말(라이언 로고·AI 공통과정 표·목록으로 보기), 글자 크기 단계 정리. 기능은 그대로
s = rep(s, '<header>\n  <h1>구름다방 · 라이언 온보딩</h1>\n  <p>카카오엔터프라이즈 7층 구름다방 · 라이언 태스크와 정오의 라디오</p>\n</header>', '<header class="k-top"><div class="k-brand"><svg viewBox="0 0 64 64" width="36" height="36" role="img" aria-label="신입 라이언"><circle cx="16.5" cy="15.5" r="6.6" fill="#efa21f"/><circle cx="47.5" cy="15.5" r="6.6" fill="#efa21f"/><ellipse cx="32" cy="35.5" rx="26" ry="24" fill="#f7b12e"/><rect x="14.5" y="26.4" width="13" height="3.6" rx="1.8" fill="#2b2118" transform="rotate(-3 21 28)"/><rect x="36.5" y="25.8" width="13" height="3.6" rx="1.8" fill="#2b2118" transform="rotate(4 43 27)"/><circle cx="22.5" cy="33.6" r="2.1" fill="#2b2118"/><circle cx="41.5" cy="33.6" r="2.1" fill="#2b2118"/><circle cx="28.2" cy="45" r="5.5" fill="#fff"/><circle cx="35.8" cy="45" r="5.5" fill="#fff"/><circle cx="32" cy="49" r="4.7" fill="#fff"/><ellipse cx="32" cy="40.8" rx="3" ry="2.2" fill="#2b2118"/></svg><span class="k-tag">AI 공통과정</span><div><h1>구름다방 · 라이언 온보딩</h1><p>7층 구름다방에서 라이언이 건네는 태스크를 받고, 정오의 라디오를 들어요</p></div></div><nav class="k-nav"><a href="../../participant/">목록으로 보기</a></nav></header>')
i = s.rfind('</style>'); assert i > 0
s = s[:i] + '\n/* 4-17 글자 위계(better-typography 기준): 캡션 13 · 본문 14~15 · 소제목 16 · 제목 20 · 페이지 제목 22. 12px 미만 없음, 줄간격 단위 없이 */\n:root{-webkit-font-smoothing:antialiased;-moz-osx-font-smoothing:grayscale;--t-cap:13px;--t-sm:14px;--t-body:15px;--t-h:16px;--t-title:20px;--t-page:22px}\n.k-top{display:flex;align-items:center;justify-content:space-between;gap:16px;margin-bottom:14px}\n.k-brand{display:flex;align-items:center;gap:12px;min-width:0}.k-brand svg{flex:0 0 auto}\n.k-tag{background:var(--k-navy);color:#fff;font-weight:800;font-size:13px;letter-spacing:.03em;padding:6px 10px;border-radius:8px;white-space:nowrap}\n.k-top h1{font-size:var(--t-page);line-height:1.25;font-weight:800;letter-spacing:-.02em;margin:0}\n.k-top p{margin:2px 0 0;font-size:var(--t-sm);line-height:1.45;color:var(--k-mut)}\n.k-nav{flex:0 0 auto;align-self:center;display:block;height:auto}.k-nav a{display:inline-flex;align-items:center;box-sizing:border-box;height:40px;min-height:0;line-height:1;padding:8px 16px;border-radius:999px;border:1px solid var(--k-line);background:#fff;color:var(--k-fg);font-weight:600;font-size:var(--t-sm);text-decoration:none;white-space:nowrap}\n@media (hover:hover){.k-nav a:hover{border-color:#cbd5e1}}\n@media (max-width:600px){.k-tag,.k-nav{display:none}.k-top h1{font-size:18px}.k-top p{font-size:13px}}\n.pm-panel,.pm-card{overscroll-behavior:contain}\n.pm-panel{font-size:var(--t-sm);line-height:1.55}\n.pm-load span{font-size:var(--t-h);font-weight:800}.pm-load b{font-size:18px;font-weight:800;font-variant-numeric:tabular-nums}\n.pm-rule,.pm-panel small,.pm-panel p.small,.pm-panel .pm-need,.pm-card .pm-need,.pm-sessrow span,#pmFoot,#pmFoot a{font-size:var(--t-cap);line-height:1.45;font-weight:400}\n.pm-sessrow span{font-weight:600;color:var(--k-mut)}\n.pm-clock{font-size:var(--t-sm);line-height:1.5;padding:8px 10px}\n.pm-guide b{display:block;font-size:var(--t-h);font-weight:800;line-height:1.35;margin-bottom:4px}.pm-guide p,.pm-guide li{font-size:var(--t-sm);line-height:1.55}\n.pm-panel h4{font-size:15px;font-weight:800;line-height:1.35;margin:14px 0 6px}.pm-panel h4 small{font-weight:400;color:var(--k-faint);margin-left:4px}\n.pm-item{font-size:var(--t-sm);line-height:1.45;font-weight:600}.pm-item b{font-size:var(--t-cap);font-variant-numeric:tabular-nums}.pm-item em,.pm-item small{font-size:var(--t-cap);font-weight:400}\n.pm-split{font-size:var(--t-cap);font-weight:600}\n.pm-card{font-size:var(--t-body);line-height:1.6}\n.pm-card h3{font-size:var(--t-title);line-height:1.3}.pm-card small,.pm-head small{font-size:var(--t-cap);line-height:1.4}\n.pm-pt{font-size:var(--t-h);font-weight:800;font-variant-numeric:tabular-nums}\n.pm-card p,.pm-card li{font-size:var(--t-body);line-height:1.6;text-wrap:pretty}.pm-card li+li{margin-top:4px}\n.pm-ryan{font-size:var(--t-body);font-weight:600;line-height:1.55}.pm-ben{font-size:var(--t-sm)}.pm-card .pm-note{font-size:var(--t-sm)}\n.pm-card h4.pm-step{font-size:var(--t-h);line-height:1.35;margin:20px 0 8px}.pm-card h5{font-size:15px;margin:12px 0 4px}\n.pm-card summary{font-size:var(--t-sm);font-weight:600;cursor:pointer}.pm-files a{font-size:var(--t-cap)}\n.pm-card pre{font-size:13.5px}\n.pm-online,.pm-pending{font-size:var(--t-sm);line-height:1.55}\n.pm-radio b{font-size:var(--t-cap);letter-spacing:.02em;color:#fcd34d}.pm-radio p{font-size:16px;line-height:1.55;margin-top:2px}\n' + s[i:]

# 4-18) 7차 QA(라이브 e0c7d40) 3D 항목
# (1) 안전 기본: 빌드 스위치(TEST_OPEN_ALL)가 켜져 있어도 2026-12-10(한국 시간)부터는 저절로 꺼짐 → 일정 시트를 못 읽어도 날짜 규칙으로 잠김
s = rep(s, "let PM_OPEN_ALL = true; // 테스트 기간 스위치(build_crew.py TEST_OPEN_ALL)",
        "let PM_OPEN_ALL = true && new Date(Date.now() + 9 * 3600e3).toISOString().slice(0, 10) < '2026-12-10'; // 테스트 기간 스위치(build_crew.py TEST_OPEN_ALL). 12/10부터는 시트가 lock=false라고 할 때만 열림")
# 공통 도우미: 오늘(한국)·회차 날인지·제출 기간이 끝났는지
s = rep(s, "const pmKD = d =>", "const pmTodayK = () => pmNow().toLocaleDateString('sv-SE'), pmIsSessDay = () => PM.rounds.current.sessions.includes(pmTodayK()), pmEnded = () => { const e = [PM.badge_deadline, PM.after_deadline].filter(Boolean).sort().pop(); return !PM_PREVIEW && !!e && pmTodayK() > e; };\nconst pmKD = d =>")
# (2) 카드 위 작은 줄: 묶음 이름·형식에 붙은 '12월 22일까지 제출'·'과정 후' 중복 빼기 (마감은 아래 📅 줄 한 번만)
s = rep(s, "<small>${esc(cat.label || '')} · ${esc(t.zone || t.id)}${t.minutes ? ' · ' + t.minutes + '분' : ''}${t.form ? ' · ' + esc(t.form) : ''}</small>",
        "<small>${(() => { const cut = x => String(x || '').replace(/\\s*·\\s*\\d+월 \\d+일까지 제출/g, '').trim(), cl = cut(cat.label), fm = cut(t.form).split(' · ').filter(w => w && w !== cl).join(' · '); return esc([cl, t.zone || t.id, t.minutes ? t.minutes + '분' : '', fm].filter(Boolean).join(' · ')); })()}</small>")
# (3) 회차를 고른 뒤 DJ: 카드가 잠겨 있으면 잠겼다고 말함
s = rep(s, "pmBubble(`${d} 회차로 골랐어요. ${pmCur && !$('#pmCard').hidden ? '이제 카드에서 이 태스크를 받을 수 있어요.' : '메뉴 보드에서 태스크를 골라 받아 보세요.'}`);",
        "pmBubble(`${d} 회차로 골랐어요. ${pmCur && !$('#pmCard').hidden ? (pmIsOpen(pmCur) ? '이제 카드에서 이 태스크를 받을 수 있어요.' : pmEnded() ? '이 태스크는 제출 기간이 끝났어요.' : '이 태스크는 아직 잠겨 있어요. 공개되면 라이언이 건네줘요.') : '메뉴 보드에서 태스크를 골라 받아 보세요.'}`);")
# (8) 회차를 누르면 목록도 바로 다시 그림
s = rep(s, "const sb = e.target.closest('[data-pmsess]'); if (sb) { pmSt.session = sb.dataset.pmsess; pmSave(); ",
        "const sb = e.target.closest('[data-pmsess]'); if (sb) { pmSt.session = sb.dataset.pmsess; pmSave(); pmRender(); ")
# (4) 회차 날이 아닌 열린 날에는 빨간 경고 대신 안내 톤
s = rep(s, "${pmSt.session ? '' : '<em class=\"pm-need\">회차를 먼저 골라야 받을 수 있어요</em>'}</p>`; }",
        "${pmSt.session ? '' : pmIsSessDay() ? '<em class=\"pm-need\">회차를 먼저 골라야 받을 수 있어요</em>' : '<em class=\"pm-hint\">내가 들은 회차를 골라 주세요. 기록이 회차별로 남아요.</em>'}</p>`; }")
# (5) 12/22이 지나면 잠긴 태스크에 시각 대신 '마감'
s = rep(s, "r === 'current' && !pmIsOpen(t) ? `<em class=\"lk\">🔒 ${esc(pmTimeOf(t.id) || '미정')}</em>`",
        "r === 'current' && !pmIsOpen(t) ? `<em class=\"lk\">🔒 ${pmEnded() ? '마감' : esc(pmTimeOf(t.id) || '미정')}</em>`")
s = rep(s, "!pmIsOpen(t) ? `<p class=\"pm-lock\">🔒 ${pmTimeOf(t.id) ? `회차 당일",
        "!pmIsOpen(t) ? `<p class=\"pm-lock\">🔒 ${pmEnded() ? `제출 기간이 끝났어요 (${esc(pmKD([PM.badge_deadline, PM.after_deadline].filter(Boolean).sort().pop()))} 마감)` : pmTimeOf(t.id) ? `회차 당일")
# (6) '다음 태스크 공개까지'는 오늘 앞으로 열릴 것만
s = rep(s, "const pmUpcoming = () => pmCurTasks().filter(t => !pmIsOpen(t)).sort(",
        "const pmUpcoming = () => pmCurTasks().filter(t => { if (pmIsOpen(t)) return false; const a = pmAt(t), n = pmNowMin(); return a != null && n != null && a > n; }).sort(")
# (7) '새 태스크 도착' 알림: 영상이 나오거나 카드를 열면 숨기고, 15초 뒤 저절로 숨김
s = rep(s, "  pmClipSeen.add(t.id); $('#pmCard').hidden = true; ov.hidden = false;", "  pmClipSeen.add(t.id); $('#pmCard').hidden = true; $('#pmNew') && ($('#pmNew').hidden = true); ov.hidden = false;")
s = rep(s, "function pmCard(t) {", "function pmCard(t) { { const nb = $('#pmNew'); if (nb && !nb.hidden && nb.dataset.pmt === t.id) nb.hidden = true; }")
s = rep(s, "nb.hidden = false; }", "nb.hidden = false; clearTimeout(window.__pmNewT); window.__pmNewT = setTimeout(() => { nb.hidden = true; }, 15000); }")
# 12/22이 지나면 머리 줄도 '제출 기간 끝'
s = rep(s, ": '오늘은 회차 날이 아니라 모두 잠겨 있어요 (회차: '", ": pmEnded() ? `제출 기간이 끝났어요 (${esc(pmKD([PM.badge_deadline, PM.after_deadline].filter(Boolean).sort().pop()))} 마감). 다음 기수에서 만나요` : '오늘은 회차 날이 아니라 모두 잠겨 있어요 (회차: '")
# (10) 퀴즈 이름
s = rep(s, "'AX 퀴즈 시작 ↗'", "'AX 방향성 퀴즈 시작 ↗'")
# (9) 휴대폰 폭에서 영상 '건너뛰기'가 아래 목록에 가리지 않게 위로
i = s.rfind('</style>'); s = s[:i] + "\n.pm-hint{color:var(--k-mut,#4b5563);font-style:normal;font-size:13px;margin-left:6px}\n@media (max-width:600px){.pm-clip button{top:12px;bottom:auto}}\n" + s[i:]

# 4-19) GPT 재QA(80c3f87): 3D 대체 화면의 2D 목록이 회차·날짜 규칙 없이 링크를 보여 줘서(과정 후 미션이 당일에도, q1이 크루 웹앱으로)
#       목록을 없애고 참가자 페이지로 안내만 함. 태스크·회차·잠금은 참가자 페이지 한 곳에서
i = s.find("    var D = JSON.parse(document.getElementById('pmData').textContent)"); j = s.find("    box.innerHTML = html;", i)
assert i > 0 and j > i
s = s[:i] + """    var html = '<div class="fb-card"><h2>3D를 열 수 없어요</h2><p>이 PC나 브라우저에서는 3D 구름다방을 띄울 수 없어요. 참가자 페이지에서 같은 태스크를 회차별로 볼 수 있어요.</p>'
      + '<p><a class="fb-go" href="../../participant/">참가자 페이지로 가기</a></p><p class="fb-small">다른 브라우저(Chrome·Edge 최신 버전)에서 다시 열면 3D가 보일 수도 있어요.</p></div>';
""" + s[j:]
s = rep(s, '<script type="application/json" id="pmData">', '<script type="application/json" id="pmData" data-unused="1">')
i = s.rfind('</style>'); s = s[:i] + "\n#pmFallback .fb-card{background:var(--k-card,#fff);border:1px solid var(--k-line,#e5e7eb);border-radius:16px;padding:24px;margin:16px 0;color:var(--k-fg,#111827)}#pmFallback h2{font-size:20px;line-height:1.3;margin:0 0 8px}#pmFallback p{font-size:15px;line-height:1.6;margin:8px 0;color:var(--k-mut,#4b5563)}#pmFallback .fb-go{display:inline-flex;align-items:center;min-height:44px;padding:0 18px;border-radius:999px;background:var(--k-blue,#2563eb);color:#fff;font-weight:700;text-decoration:none}#pmFallback .fb-small{font-size:13px;color:var(--k-faint,#6b7280)}\n" + s[i:]

# 4-19 b) Grok QA(80c3f87)
# (3) 과정 후 태스크는 참가자 페이지와 같은 규칙: 회차 다음 날부터 열림(당일 12:00 시각 공개 안 함), 잠금 문구 '🔒 12/11부터'
s = rep(s, "const pmAt = t => {", "const pmAt = t => { if (t.slot === 'after') return null;")
s = rep(s, "const pmTimeOf = id => ", "const pmAfterFrom = () => { const d = new Date((pmSession() || PM.rounds.current.sessions[0]) + 'T12:00:00'); d.setDate(d.getDate() + 1); return (d.getMonth() + 1) + '/' + d.getDate(); };\nconst pmTimeOf = id => PM.tasks.some(x => x.id === id && x.slot === 'after') ? pmAfterFrom() + '부터' : ")
s = rep(s, "pmTimeOf(t.id) ? `회차 당일 ${esc(pmTimeOf(t.id))}에 라이언이 건네줘요`", "t.slot === 'after' ? `회차 다음 날(${esc(pmAfterFrom())})부터 열려요 · ${esc(pmKD(PM.after_deadline || ''))}까지 제출` : pmTimeOf(t.id) ? `회차 당일 ${esc(pmTimeOf(t.id))}에 라이언이 건네줘요`")
# (1) 회차 아닌 날·마감 뒤 DJ 첫인사·기본 멘트를 머리 줄(배너)과 같은 말로
s = rep(s, "const pmKD = d =>", "const pmDayMsg = () => { if (PM_PREVIEW || pmIsSessDay()) return ''; if (pmEnded()) return `제출 기간이 끝났어요 (${pmKD([PM.badge_deadline, PM.after_deadline].filter(Boolean).sort().pop())} 마감). 다음 기수에서 만나요.`; if (PM.tasks.some(t => t.round === 'current' && t.slot === 'after' && pmIsOpen(t))) return `오늘은 회차 날이 아니에요. 과정 후 태스크는 ${pmKD(PM.after_deadline || '')}까지 제출할 수 있어요.`; return `오늘은 회차 날이 아니라 태스크가 잠겨 있어요. 회차 당일(${PM.rounds.current.sessions.map(x => x.slice(5).replace('-', '/')).join(' · ')})에 열려요.`; };\nconst pmKD = d =>")
s = rep(s, "setTimeout(() => pmBubble(pmSt.session ? '안녕하세요.", "setTimeout(() => pmBubble(pmDayMsg() ? '안녕하세요. 카카오엔터프라이즈 라디오입니다. ' + pmDayMsg() : pmSt.session ? '안녕하세요.")
s = rep(s, "else pmBubble('회차 당일, 시간이 되면 태스크가 하나씩 공개돼요.'); return; }", "else pmBubble(pmDayMsg() || '회차 당일, 시간이 되면 태스크가 하나씩 공개돼요.'); return; }")
# (4) 좁은 창: 높이를 너비의 0.8배로 묶던 것 → 창 높이에 맞춤(너비의 1.8배까지)
s = rep(s, "window.innerHeight - Math.max(0, r.top + window.scrollY) - 64, w * 0.8)))", "window.innerHeight - Math.max(0, r.top + window.scrollY) - 64, w * 1.8)))")
# (5) 로딩 막대 접기 기준도 600px로(4-15와 같은 기준)
s = rep(s, "e.target.closest('#pmLoad') && matchMedia('(max-width:900px)')", "e.target.closest('#pmLoad') && matchMedia('(max-width:600px)')")

# (3-2) 회차 아닌 날 목록 잠금 표시: 당일 태스크는 시각 대신 '회차 당일'
s = rep(s, "🔒 ${pmEnded() ? '마감' : esc(pmTimeOf(t.id) || '미정')}</em>", "🔒 ${pmEnded() ? '마감' : !PM_PREVIEW && !pmIsSessDay() && t.slot !== 'after' ? '회차 당일' : esc(pmTimeOf(t.id) || '미정')}</em>")

# 4-20) 양팀 QA(a193853) 보류 1건: 회전 뒤 휠을 굴리면 인물·가구가 화면을 가림
#  (a) 카메라와 보는 점 사이에 낀 작은 물체(벽 충돌 대상이 아닌 것)는 반투명(0.25)으로, 벗어나면 원래대로. 라이언 눈높이 모드는 그대로
#  (b) 휠 줌 최소 거리 0.4m → 0.8m
s = rep(s, "controls.update(); busy = false; } }); }", """controls.update(); busy = false; } }); }
  { const fr = new THREE.Raycaster(), fd = new THREE.Vector3(); let faded = new Set(); // 가리는 물체 반투명
    const fadeM = m => { const c = m.clone(); c.transparent = true; c.opacity = 0.25; c.depthWrite = false; return c; };
    const fade = (o, on) => { if (on && !o.userData.pmFadeM) { o.userData.pmFadeM = o.material; o.material = Array.isArray(o.material) ? o.material.map(fadeM) : fadeM(o.material); }
      else if (!on && o.userData.pmFadeM) { const cur = o.material; o.material = o.userData.pmFadeM; delete o.userData.pmFadeM; (Array.isArray(cur) ? cur : [cur]).forEach(m => m.dispose()); } };
    controls.addEventListener('change', () => { const now = new Set(), d = camera.position.distanceTo(controls.target);
      if (!state.lookAround && d > 0.7) { fd.subVectors(controls.target, camera.position).normalize(); fr.set(camera.position, fd); const hv = window.__pmHome, back = hv && Math.hypot(controls.target.x - hv.t.x, controls.target.z - hv.t.z) < 0.5 && (camera.position.x - hv.t.x) * hv.f.x + (camera.position.z - hv.t.z) * hv.f.z < 0; fr.far = d - (back ? 0.1 : 0.6);
        for (const h of fr.intersectObjects(scene.children, true)) { const o = h.object; if (o.isMesh && o.visible && o.material && (o.userData.pmFadeM || !pmCamWall(o))) now.add(o); } }
      faded.forEach(o => { if (!now.has(o)) fade(o, false); }); now.forEach(o => fade(o, true)); faded = now; }); }""")
# 라이언 뒤로 돌아가면(손님 쪽의 반대) 라이언 자신도 반투명 대상. 앞쪽에서는 라이언을 흐리게 하지 않음
s = rep(s, "fit(); applyAngle(PRESETS[0]);", "fit(); applyAngle(PRESETS[0]); window.__pmHome = { t: new THREE.Vector3(79.4, 1.45, 11.4), f: new THREE.Vector3(0, 0, 1) }; // 라이언 자리(x 79.4 · z 11.45), 손님 쪽(+z)을 봄")
s = rep(s, "controls.minDistance = Math.min(0.4, dd)", "controls.minDistance = Math.min(0.8, dd)")

#  (c) 브라우저 시간대가 달라도 한국 시간 기준: pmNow()가 KST 벽시계(연월일시분이 KST와 같은 로컬 Date)를 돌려줌. 나머지 날짜·시각 코드는 그대로
s = rep(s, "function pmNow() { const d = new Date(Date.now() + PM_SKEW);", "function pmNow() { const k = new Date(Date.now() + PM_SKEW + 9 * 3600e3), d = new Date(k.getUTCFullYear(), k.getUTCMonth(), k.getUTCDate(), k.getUTCHours(), k.getUTCMinutes(), k.getUTCSeconds());")
s = rep(s, "const d = new Date(iso); if (!isNaN(d)) return d.getHours() * 60 + d.getMinutes();", "const d = new Date(Date.parse(iso) + 9 * 3600e3); if (!isNaN(d)) return d.getUTCHours() * 60 + d.getUTCMinutes();")
s = rep(s, "const pmToday = () => new Date().toISOString().slice(0, 10);", "const pmToday = () => pmNow().toLocaleDateString('sv-SE');")

#  (d) 사람인 테스터 피드백(추천안): 왼쪽 목록을 넓히고 글자 키움, 카드 설명 바로 아래 '실습 페이지 열기' 버튼(퀴즈 제외). 라이언 카드 받기 흐름은 그대로
s = rep(s, "<p>${esc(t.desc || '')}</p>", "<p>${esc(t.desc || '')}</p>${/^q\\d/.test(t.id) ? '' : `<p class=\"pm-golink\"><a href=\"${HANDSON}index.html#${esc(t.id)}\" target=\"_blank\" rel=\"noopener\">📘 실습 페이지 열기 ↗</a></p>`}")
i = s.rfind('</style>'); s = s[:i] + "\n@media (min-width:901px){.pm-panel{width:min(380px,40%);font-size:15px}}\n.pm-golink{margin:10px 0}.pm-golink a{display:inline-flex;align-items:center;min-height:44px;padding:0 16px;border-radius:999px;background:var(--k-blue-soft,#eff6ff);border:1px solid var(--k-blue-line,#bfdbfe);color:var(--k-blue,#2563eb);font-weight:700;text-decoration:none}\n" + s[i:]

# 4-20 e) 어사이드 QA(75e0cde) 3D 항목
# (1) 회차 날이 아니면 추첨 줄은 '회차 당일 12:00 · 13:00 추첨' (과정 전 날짜에 '오늘 추첨 끝'이 나오던 것)
s = rep(s, "const draw = n == null ? '회차 당일 12:00 · 13:00 추첨'", "const draw = n == null || !pmIsSessDay() ? '회차 당일 12:00 · 13:00 추첨'")
# (2) q1 카드: 제출 버튼은 퀴즈를 연 뒤에 생김
s = rep(s, "'<p class=\"pm-note\">퀴즈를 마치고 아래 버튼으로 크루 웹앱을 열어 결과를 내면 돼요.</p>'", "'<p class=\"pm-note\">퀴즈를 마치면 아래에 제출 버튼이 생겨요. 그 버튼으로 크루 웹앱에서 결과를 내면 돼요.</p>'")
# (3) 잠금·마감 표시가 '확인 대기'·'진행 중'보다 먼저 (제출 확인은 그대로 맨 앞)
s = rep(s, "pmSt.opened.includes(t.id) ? '<em class=\"go\">확인 대기</em>' : pmSt.taken.includes(t.id) ? '<em class=\"go\">진행 중</em>'", "pmSt.opened.includes(t.id) && !(r === 'current' && !pmIsOpen(t)) ? '<em class=\"go\">확인 대기</em>' : pmSt.taken.includes(t.id) && !(r === 'current' && !pmIsOpen(t)) ? '<em class=\"go\">진행 중</em>'")
s = rep(s, "pmSt.taken.includes(t.id) ? 'taken' : lock ? 'lock' : ''", "lock ? 'lock' : pmSt.taken.includes(t.id) ? 'taken' : ''")
# (4) 뱃지 기준 한 줄 (양 님 확정: #5 뺀 12개 모두 제출, 정답 여부와 무관)
s = rep(s, "'퀴즈 2개 + 회사 규칙 설정(#0)이면 수료, 실습은 선택(보너스)'}</small>`;", "'퀴즈 2개 + 회사 규칙 설정(#0)이면 수료, 실습은 선택(보너스)'}</small>` + ((PM.badge || []).length ? `<small class=\"pm-rule\">🏅 뱃지: ${PM.tasks.filter(x => x.round === 'current' && !(PM.badge || []).includes(x.id)).map(x => x.zone || x.id).join('·')} 뺀 ${(PM.badge || []).length}개 모두 제출 · ${esc(pmKD(PM.badge_deadline || ''))}까지</small>` : '');")
# (5) 포인트 보드 이름: 제목에 번호가 이미 있으면 다시 붙이지 않음
s = rep(s, "name: `${t.zone || ''} ${t.title}`.trim()", "name: (t.zone && !String(t.title).startsWith(t.zone) ? t.zone + ' ' : '') + t.title")

# 4-21) 첫 로딩 '제출 상태를 불러오지 못했어요'(양 님 11/30, 새로고침하면 정상): 크루 웹앱(Apps Script)이 오래 쉬다 깨어날 때 첫 응답이 12초를 넘기는 경우로 추정
#  - 기다림 12초 → 25초, 늦게 온 응답도 받아서 반영(콜백을 지우지 않음)
#  - 실패해도 자동으로 3번 다시 확인(5·15·30초 뒤). 그동안은 '확인하는 중' 안내, 3번 다 실패한 뒤에만 '불러오지 못했어요'
s = rep(s, "const end = st => { if (done) return; done = true; pmMeState = st; try { delete window[cb]; } catch (e) { } sc.remove();", "const end = (st, keep) => { if (done) return; done = true; pmMeState = st; if (!keep) { try { delete window[cb]; } catch (e) { } sc.remove(); }")
s = rep(s, "window[cb] = d => { clearTimeout(tmo); pmMe = d;", "window[cb] = d => { clearTimeout(tmo); if (done) { done = false; try { sc.remove(); } catch (e) { } } pmMe = d;")
s = rep(s, "const fail = () => { if (done) return; clearTimeout(tmo); end('blocked'); if (pmMeTry < 2) { pmMeTry++; setTimeout(() => pmFetchMe(true), pmMeTry * 15000); } };",
          "const fail = late => { if (done) return; clearTimeout(tmo); const more = pmMeTry < 3; end(more ? 'retry' : 'blocked', late); if (more) { pmMeTry++; setTimeout(() => { if (pmMeState !== 'ok') pmFetchMe(true); }, [5000, 15000, 30000][pmMeTry - 1]); } };")
s = rep(s, "sc.onerror = fail; const tmo = setTimeout(fail, 12000);", "sc.onerror = () => fail(false); const tmo = setTimeout(() => fail(true), 25000);")
s = rep(s, "pmMeState === 'loading' ? '크루 웹앱에서 내 제출을 확인하는 중…'", "pmMeState === 'loading' || pmMeState === 'retry' ? '크루 웹앱에서 내 제출을 확인하는 중…' + (pmMeTry ? ` (자동으로 다시 확인 ${pmMeTry}/3)` : '')")
# 뱃지 진행 n/12 (제출 확인된 것만 셈, 정답 여부와 무관)
s = rep(s, "`<small class=\"pm-rule\">🏅 뱃지: ${", "`<small class=\"pm-rule\">🏅 뱃지 <b>${(PM.badge || []).filter(id => pmSt.done.includes(id)).length}/${(PM.badge || []).length}</b> · ${")

# 4-22) Claude 2차 QA(a17b3cb) 3D 항목
# (1) 카드 소개 화자: 라이언 대사(🦁 “…”) → 구름다방 DJ. 문구 원본은 tasks-catalog.json의 dj
s = rep(s, "${t.ryan ? `<p class=\"pm-ryan\">🦁 “${esc(t.ryan)}”</p>` : ''}", "${t.dj ? `<p class=\"pm-ryan\"><b class=\"pm-dj\">📻 구름다방 DJ</b> ${esc(t.dj)}</p>` : ''}")
i = s.rfind('</style>'); s = s[:i] + "\n.pm-ryan .pm-dj{display:block;font-size:13px;color:var(--k-acc,#b45309);margin-bottom:2px}\n" + s[i:]
# (2) 목록·'처음이라면'·새 태스크 알림·'다음 태스크'로 열어도, 열린 태스크를 처음 받을 때는 라디오 멘트 + 카드 전달 영상(태스크마다 한 번)
s = rep(s, "function pmTalk() {", "const pmGiven = new Set();\nfunction pmGive(t) { if (t && t.round === 'current' && pmIsOpen(t) && !pmSt.done.includes(t.id) && !pmGiven.has(t.id)) { pmGiven.add(t.id); pmBubble(pmRadioLine(t)); pmHandoff(t); pmAnnounce(t); } else if (t) pmCard(t); }\nfunction pmTalk() {")
s = rep(s, "pmBubble(pmRadioLine(t)); pmHandoff(t); pmAnnounce(t);\n}", "pmGiven.add(t.id); pmBubble(pmRadioLine(t)); pmHandoff(t); pmAnnounce(t);\n}")
s = rep(s, "const b = e.target.closest('[data-pmt]'); if (b) { const t = PM.tasks.find(x => x.id === b.dataset.pmt); pmCard(t); return; }", "const b = e.target.closest('[data-pmt]'); if (b) { const t = PM.tasks.find(x => x.id === b.dataset.pmt); pmGive(t); return; }")
s = rep(s, "e.target.hidden = true; if (t) pmCard(t); return; }", "e.target.hidden = true; if (t) pmGive(t); return; }")
s = rep(s, "if (e.target.id === 'pmStart') { const t = pmFirst(); if (t) pmCard(t);", "if (e.target.id === 'pmStart') { const t = pmFirst(); if (t) pmGive(t);")
s = rep(s, "if (t) pmCard(t); else toast('지금 열린 태스크는 모두 받았어요.');", "if (t) pmGive(t); else toast('지금 열린 태스크는 모두 받았어요.');")
# (3) 카운트다운에 짧은 이름: '다음 태스크 #5 환불 대상 찾기 공개까지'
s = rep(s, "`다음 태스크 ${esc(up.zone || '')} 공개까지", "`다음 태스크 ${esc(up.zone && String(up.title || '').startsWith(up.zone) ? up.title : (up.zone || ''))} 공개까지")

# (4) 수료 100%면 크루 웹앱 v0.9.12 수료증 화면 링크: /exec?cert=1&session=12/10
s = rep(s, "'✓ 수료 완료 · 추가 실습 권장 (실습은 보너스 포인트)'", "'✓ 수료 완료 · 추가 실습 권장 (실습은 보너스 포인트)' + (CREW_APP ? ` <a class=\"pm-cert\" href=\"${esc(CREW_APP + '?cert=1' + (pmSt.session ? '&session=' + encodeURIComponent(pmSt.session.slice(5).replace('-', '/')) : ''))}\" target=\"_blank\" rel=\"noopener\">수료증 보기 · 인쇄 ↗</a>` : '')")
i = s.rfind('</style>'); s = s[:i] + "\n.pm-cert{display:inline-flex;align-items:center;min-height:32px;margin-left:6px;padding:0 12px;border-radius:999px;background:var(--k-blue,#2563eb);color:#fff!important;font-weight:700;text-decoration:none}\n" + s[i:]

# 4-23) instinct 피드백(0b89f75)
# (1) 🗂 카드 받기: 라디오 자막 상자가 버튼 위를 덮어 클릭이 막혔음 → 자막은 클릭을 통과시키고, 버튼은 '🗂️ 카드 받기' 알약 모양으로 크게
i = s.rfind('</style>'); s = s[:i] + "\n.pm-radio{pointer-events:none}\n.pm-badge{width:auto;height:44px;padding:0 16px;border-radius:999px;font-size:15px;font-weight:700;color:#111827;white-space:nowrap;z-index:12;box-shadow:0 4px 14px rgba(0,0,0,.35)}\n" + s[i:]
s = rep(s, 'aria-label="라이언에게서 태스크 카드 받기">🗂️</button>', 'aria-label="라이언에게서 태스크 카드 받기">🗂️ 카드 받기</button>')
# (2) '구름다방 음악': 코드 합성 음악 대신 ambience/onair_01~03.mp3를 차례로 재생(서로 다른 파일: 크기는 같지만 md5가 다름). 파일을 못 열면 예전 합성 음악
s = rep(s, "$('#radioBtn').addEventListener('click', () => radio.toggle());\n$('#radioVol').addEventListener('input', e => radio.vol(+e.target.value));",
 "const pmMusic = (() => { const L = ['ambience/onair_01_cumulus_noon.mp3', 'ambience/onair_02_above_the_clouds.mp3', 'ambience/onair_03_cloud_latte.mp3']; const a = new Audio(); a.preload = 'none'; let i = 0, on = false;\n"
 "  const mark = v => { on = v; $('#radioBtn').setAttribute('aria-pressed', String(v)); $('#radioBtn').textContent = v ? '음악 멈춤' : '▶ 구름다방 음악'; };\n"
 "  a.volume = +($('#radioVol')?.value || 0.5); a.addEventListener('ended', () => { i = (i + 1) % L.length; a.src = L[i]; a.play().catch(() => { }); });\n"
 "  return { toggle() { if (on) { a.pause(); radio.stop(); mark(false); return; } if (!a.src) a.src = L[i]; $('#radioBtn').textContent = '음악 불러오는 중…'; a.play().then(() => mark(true)).catch(() => { radio.start(); on = true; }); }, vol(v) { a.volume = v; radio.vol(v); }, duck(d) { a.volume = d ? Math.min(a.volume, 0.15) : +($('#radioVol')?.value || 0.5); } }; })();\n"
 "$('#radioBtn').addEventListener('click', () => pmMusic.toggle()); $('#radioVol').addEventListener('input', e => pmMusic.vol(+e.target.value));")
# (3) 라디오 이름 하나로: 구름다방 라디오
s = s.replace("안녕하세요. 카카오엔터프라이즈 라디오입니다.", "안녕하세요. 구름다방 라디오입니다.")
# (4) 카드를 열면 맨 위로 스크롤·제목에 포커스, 시작 버튼을 카드 위쪽에도. 크루 웹앱으로 가는 버튼 옆에 '회사 구글 계정 필요'
s = rep(s, "function pmCard(t) {", """function pmCard(t) { const c = $('#pmCard'), fresh = c.hidden || c.dataset.tid !== t.id; pmCard0(t); c.dataset.tid = t.id; pmCardPost(c, fresh); }
function pmCardPost(c, fresh) { if (c.hidden) return;
  const tk = c.querySelector('#pmTake'), h3 = c.querySelector('h3'), head = h3 && h3.parentElement && h3.parentElement.parentElement;
  if (tk && head && !c.querySelector('.pm-take-top')) { const w = document.createElement('p'); w.className = 'pm-take-top'; const bt = document.createElement('button'); bt.className = 'primary'; bt.type = 'button'; bt.textContent = tk.textContent; bt.disabled = tk.disabled; bt.onclick = () => tk.click(); w.appendChild(bt); head.after(w); }
  c.querySelectorAll('#pmTake, .pm-take-top button, #pmSubmit').forEach(x => { if (/크루 웹앱/.test(x.textContent) && !(x.nextElementSibling && x.nextElementSibling.classList.contains('pm-acct'))) x.insertAdjacentHTML('afterend', '<small class="pm-acct">회사 구글 계정(@kakaoenterprise.com)으로 로그인해요</small>'); });
  if (fresh) { c.scrollTop = 0; if (h3) { h3.tabIndex = -1; h3.focus({ preventScroll: true }); } c.classList.remove('pm-flash'); void c.offsetWidth; c.classList.add('pm-flash'); } }
function pmCard0(t) {""")
i = s.rfind('</style>'); s = s[:i] + "\n.pm-take-top{margin:8px 0 4px}.pm-take-top button{width:100%}.pm-acct{display:block;font-size:12px;color:var(--k-faint,#6b7280);margin:4px 0 0}\n#pmCard h3:focus{outline:none}\n@keyframes pmFlash{0%{box-shadow:0 0 0 0 rgba(37,99,235,.55)}100%{box-shadow:0 0 0 14px rgba(37,99,235,0)}}.pm-flash{animation:pmFlash .9s ease-out 1}\n@media (prefers-reduced-motion:reduce){.pm-flash{animation:none}}\n" + s[i:]
# (5) 회차 선택 공유: localStorage 'kep:session' = JSON "12/10" (퀴즈·참가자 페이지와 같은 키). 3D 내부 기록 gb:pm2는 '2026-12-10' 그대로
s = rep(s, "set session(v) { pmAll.session = v; },", "set session(v) { pmAll.session = v; try { if (v) localStorage.setItem('kep:session', JSON.stringify(v.slice(5).replace(/^0/, '').replace('-0', '-').replace('-', '/'))); } catch (e) { } },")
s = rep(s, "get done() { return pmConfirmed(); } };", "get done() { return pmConfirmed(); } };\ntry { if (!pmAll.session) { const k = JSON.parse(localStorage.getItem('kep:session') || 'null'), hit = PM.rounds.current.sessions.find(x => (+x.slice(5, 7)) + '/' + (+x.slice(8, 10)) === k); if (hit) pmAll.session = hit; } } catch (e) { }")
# (6) 하단 제출 상태 문구 완화(오류처럼 보이지 않게)
s = rep(s, "'제출 상태를 불러오지 못했어요. 회사 계정으로 로그인했는지 확인하고, 크루 웹앱의 ‘내 포인트’에서 직접 확인해 주세요. 잠시 뒤 새로고침을 눌러도 돼요.'", "'내 포인트는 회사 구글 계정으로 크루 웹앱에 로그인하면 보여요. 로그인한 뒤 새로고침을 눌러 주세요.'")
s = rep(s, "'회사 구글 계정으로 크루 웹앱에 로그인하면 내 제출이 여기 반영돼요.'", "'내 포인트는 회사 구글 계정으로 크루 웹앱에 로그인하면 보여요. 로그인한 뒤 새로고침을 눌러 주세요.'")
# (7) 다음 기수 태스크: '확정 전' → '다음 기수 공개 예정'
s = rep(s, "return t.points == null ? '확정 전' :", "return t.points == null ? (t.round === 'next' ? '다음 기수 공개 예정' : '포인트 미정') :")
# (8) 뱃지 줄을 모순 없이: '뱃지: #5 빼고 12개 모두 제출 · 지금 0/12 · 12월 22일까지'
s = rep(s, "🏅 뱃지 <b>${(PM.badge || []).filter(id => pmSt.done.includes(id)).length}/${(PM.badge || []).length}</b> · ${PM.tasks.filter(x => x.round === 'current' && !(PM.badge || []).includes(x.id)).map(x => x.zone || x.id).join('·')} 뺀 ${(PM.badge || []).length}개 모두 제출 · ${esc(pmKD(PM.badge_deadline || ''))}까지</small>`",
          "🏅 뱃지: ${PM.tasks.filter(x => x.round === 'current' && !(PM.badge || []).includes(x.id)).map(x => x.zone || x.id).join('·')} 빼고 ${(PM.badge || []).length}개 모두 제출 · 지금 <b>${(PM.badge || []).filter(id => pmSt.done.includes(id)).length}/${(PM.badge || []).length}</b> · ${esc(pmKD(PM.badge_deadline || ''))}까지</small>`")

# 4-24) Grok QA(a17b3cb, 1969e93에도 남음)
# (1) 노란 안내 상자: 회차를 고른 뒤·회차 아닌 날·마감 뒤에 맞는 제목과 문장. 마감 뒤에는 '처음이라면' 버튼 숨김
s = rep(s, "return `<div class=\"pm-guide\"><b>오늘은 라이언의 첫 출근을 도와주세요.</b><p>먼저 내 참가 회차를 고르세요. 필수 과정을 마친 뒤, 내 업무와 가까운 실습을 선택하면 됩니다. 처음이라면 ‘라이언 보고서의 실수 찾기’를 추천해요. 실습이 끝나면 내 업무에 다시 쓸 요청문 하나를 가져갈 수 있어요.</p>`",
 "const dm = pmDayMsg(), ended = pmEnded(), tip = '처음이라면 ‘라이언 보고서의 실수 찾기’를 추천해요. 실습이 끝나면 내 업무에 다시 쓸 요청문 하나를 가져갈 수 있어요.';\n"
 "  return `<div class=\"pm-guide\"><b>${ended ? '제출 기간이 끝났어요.' : dm ? (/과정 후/.test(dm) ? '과정 후 태스크를 이어서 해요.' : '회차 당일에 만나요.') : '오늘은 라이언의 첫 출근을 도와주세요.'}</b><p>${!pmSt.session ? '먼저 내 참가 회차를 고르세요. 필수 과정을 마친 뒤, 내 업무와 가까운 실습을 선택하면 됩니다. ' + tip : ended ? esc(dm) + ' 내 포인트와 수료증은 크루 웹앱에서 볼 수 있어요.' : dm ? esc(dm) : '필수 과정(퀴즈 2개 → 회사 규칙 #0)을 마친 뒤, 내 업무와 가까운 실습을 선택하면 됩니다. ' + tip}</p>`")
s = rep(s, "+ `<button class=\"primary\" id=\"pmStart\">", "+ (pmEnded() ? '</div>' : '') + (pmEnded() ? '' : `<button class=\"primary\" id=\"pmStart\">")
s = rep(s, "약 ${['q1', 'q2', 'm0', 'm6'].reduce((a, id) => a + (PM.tasks.find(t => t.id === id)?.minutes || 0), 0)}분)`}</button></div>`;", "약 ${['q1', 'q2', 'm0', 'm6'].reduce((a, id) => a + (PM.tasks.find(t => t.id === id)?.minutes || 0), 0)}분)`}</button></div>`);")
# (2) 회차 당일 첫 라디오 멘트를 상태 줄과 같게: 시작 전·강의 중·다음 태스크 공개까지·모두 공개
s = rep(s, "const pmKD = d =>", "const pmStateMsg = () => { if (pmDayMsg()) return pmDayMsg(); const ph = pmPhase(); if (ph === 'off') return ''; if (ph === 'before') return `세션은 ${PM_SCHED.start}에 시작해요. 처음 ${PM_SCHED.lecture}분은 강의이고, ${pmFmt(pmHandsOn())}부터 라이언이 태스크를 건네줘요.`; if (ph === 'lecture') return `지금은 강의 시간이에요. ${pmFmt(pmHandsOn())}부터 라이언이 태스크를 건네줘요.`; const up = pmUpcoming(); return up ? `열린 태스크는 라이언에게서 받아 가세요. 다음 태스크 ${up.title || up.zone || ''}는 ${pmTimeOf(up.id) || '곧'}에 공개돼요.` : '오늘 태스크가 모두 공개됐어요. 라이언에게서 카드를 받아 가세요.'; };\nconst pmKD = d =>")
s = rep(s, "pmSt.session ? '안녕하세요. 구름다방 라디오입니다. 시간이 되면 태스크가 하나씩 공개되고, 라이언이 카드를 건네줘요.'", "pmSt.session ? '안녕하세요. 구름다방 라디오입니다. ' + (pmStateMsg() || '시간이 되면 태스크가 하나씩 공개되고, 라이언이 카드를 건네줘요.')")

# 4-25) yang 재검증(라이브 1969e93·abeef65)
# (1) 음악: 화면에 보이는 <audio id="pmMusic" src="ambience/onair_01…">로 재생. 파일을 못 불러오면(확인 요청·재생 실패) 음악 버튼과 볼륨을 숨김. 합성 음악으로 넘어가지 않음(무음인데 '음악 멈춤'으로 바뀌던 것)
s = rep(s, "const pmMusic = (() => { const L = ['ambience/onair_01_cumulus_noon.mp3', 'ambience/onair_02_above_the_clouds.mp3', 'ambience/onair_03_cloud_latte.mp3']; const a = new Audio(); a.preload = 'none'; let i = 0, on = false;",
 "const pmMusic = (() => { const L = ['ambience/onair_01_cumulus_noon.mp3', 'ambience/onair_02_above_the_clouds.mp3', 'ambience/onair_03_cloud_latte.mp3']; const a = document.createElement('audio'); a.id = 'pmMusic'; a.preload = 'none'; a.src = L[0]; a.hidden = true; document.body.appendChild(a); let i = 0, on = false;\n"
 "  const gone = () => { on = false; ['#radioBtn', '#radioVol'].forEach(q => { const e = $(q); if (e) e.hidden = true; }); };\n"
 "  a.addEventListener('error', gone); fetch(L[0], { method: 'HEAD' }).then(r => { if (!r.ok) gone(); }).catch(() => { });")
s = rep(s, "a.play().then(() => mark(true)).catch(() => { radio.start(); on = true; });", "a.play().then(() => mark(true)).catch(() => { mark(false); toast('음악을 재생하지 못했어요.'); });")
s = rep(s, "if (on) { a.pause(); radio.stop(); mark(false); return; }", "if (on) { a.pause(); mark(false); return; }")
s = rep(s, "vol(v) { a.volume = v; radio.vol(v); }", "vol(v) { a.volume = v; }")
# (2) 퀴즈 카드도 처음부터 '크루 웹앱에 제출' 버튼 + 회사 계정 안내(다른 카드와 같은 형식)
s = rep(s, "PM_FORM[t.id] ? '이 태스크 받기 · 크루 웹앱에서 열기 ↗' : '이 태스크 받기'}</button>`}", "PM_FORM[t.id] ? '이 태스크 받기 · 크루 웹앱에서 열기 ↗' : '이 태스크 받기'}</button>${t.form_url && PM_FORM[t.id] ? `<button id=\"pmSubmit\">${t.id === 'q1' ? '크루 웹앱에 내 단계 제출 ↗' : '크루 웹앱에 결과 제출 ↗'}</button>` : ''}`}")
# (3) 회차 공유: kep:session(퀴즈·참가자 페이지와 같은 키)이 있으면 가장 최근 선택으로 보고 그 회차로 시작
s = rep(s, "try { if (!pmAll.session) { const k = JSON.parse(localStorage.getItem('kep:session') || 'null')", "try { { const k = JSON.parse(localStorage.getItem('kep:session') || 'null')")
# (4) 라디오 자막이 잘리지 않게(높이 제한·스크롤 없앰). 카드 받기 버튼은 자막 아래로 비켜 섬
i = s.rfind('</style>'); s = s[:i] + "\n.pm-radio{max-height:none;overflow:visible}\n@media (max-width:600px){.pm-radio{top:8px;padding:8px 12px}.pm-radio p{font-size:15px;line-height:1.5}}\n" + s[i:]
s = rep(s, "b.style.top = Math.max(8, y - b.offsetHeight - 6) + 'px';", "{ let tp = Math.max(8, y - b.offsetHeight - 6); const rb = $('#pmBubble'); if (rb && !rb.hidden) { const q = rb.getBoundingClientRect(), bl = b.offsetLeft; if (bl < q.right - fr.left && bl + b.offsetWidth > q.left - fr.left) tp = Math.max(tp, q.bottom - fr.top + 8); } b.style.top = tp + 'px'; }")
# (5) 휴대폰: 목록을 3D 위에 겹친 아래쪽 시트(안쪽 스크롤) → 3D 아래에 펼쳐 놓아 페이지 스크롤 하나로. 3D 높이는 화면의 55%
i = s.rfind('</style>'); s = s[:i] + "\n@media (max-width:600px){#frame{overflow:visible}.pm-panel{position:relative;left:auto;right:auto;top:auto;bottom:auto;max-height:none;overflow:visible;z-index:1;margin-top:12px;border-radius:16px;box-shadow:0 0 0 1px var(--k-line,#e5e7eb)}}\n" + s[i:]
s = rep(s, "window.innerHeight - Math.max(0, r.top + window.scrollY) - 64, w * 1.8)))", "w <= 600 ? window.innerHeight * 0.55 : window.innerHeight - Math.max(0, r.top + window.scrollY) - 64, w * 1.8)))")
# (6) 본문 글자: 목록 15px, 카드 본문 16px(휴대폰도 16px), 14px 본문 없앰
i = s.rfind('</style>'); s = s[:i] + "\n.pm-panel{font-size:15px}.pm-card{font-size:16px}.pm-card p,.pm-card li{font-size:16px;line-height:1.6}.pm-card .pm-note,.pm-card small{font-size:14px}\n" + s[i:]
# (7) 첫 로드 줄이기: 쓰지 않는 구글 웹폰트(IBM Plex Sans KR·Noto Sans KR 4굵기·IBM Plex Mono) 빼고, Pretendard는 필요한 글자만 받는 dynamic-subset으로
s = rep(s, '<link rel="preconnect" href="https://fonts.googleapis.com">', '')
s = rep(s, '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=IBM+Plex+Sans+KR:wght@400;500;600&family=Noto+Sans+KR:wght@400;500;700;900&family=IBM+Plex+Mono:wght@400;500&display=swap">', '')
s = rep(s, "pretendard@v1.3.9/dist/web/variable/pretendardvariable.min.css", "pretendard@v1.3.9/dist/web/variable/pretendardvariable-dynamic-subset.min.css")
s = rep(s, '--f-ui:"IBM Plex Sans KR",system-ui,', '--f-ui:"Pretendard Variable",Pretendard,system-ui,')
s = rep(s, '--f-mono:"IBM Plex Mono",ui-monospace,', '--f-mono:ui-monospace,')

# ===== 4-26: 어사이드 2차 QA(3D 사소 5) + GPT 회차 정규화 + Claude 3차 QA(모바일 카드 받기) =====
# (1) 첫 로딩: 확인 전('')·재시도 중에는 '확인하는 중… n/3', 로그인 안내는 3번 다 안 된 뒤에만
s = rep(s, "window[cb] = d => { clearTimeout(tmo); if (done) { done = false; try { sc.remove(); } catch (e) { } } pmMe = d; pmMeTry = 0; if (d?.ok && !pmAll.session && pmNormS(d.session)) pmAll.session = pmNormS(d.session); end(d?.ok ? 'ok' : 'login'); };",
        "window[cb] = d => { clearTimeout(tmo); if (done) { done = false; try { sc.remove(); } catch (e) { } } pmMe = d; if (d?.ok) { pmMeTry = 0; if (!pmAll.session && pmNormS(d.session)) pmAll.session = pmNormS(d.session); end('ok'); } else if (pmMeTry < 3) { end('retry'); pmMeTry++; setTimeout(() => { if (pmMeState !== 'ok') pmFetchMe(true); }, [4000, 8000, 15000][pmMeTry - 1]); } else end('login'); };")
s = rep(s, "pmMeState === 'loading' || pmMeState === 'retry' ? '크루 웹앱에서 내 제출을 확인하는 중…' + (pmMeTry ? ` (자동으로 다시 확인 ${pmMeTry}/3)` : '')",
        "pmMeState === '' || pmMeState === 'loading' || pmMeState === 'retry' ? '크루 웹앱에서 내 제출을 확인하는 중…' + (pmMeTry ? ` ${pmMeTry}/3` : '')")
s = rep(s, "if (e.target.id === 'pmCheck' || e.target.id === 'pmRefresh') { pmFetchMe(true);", "if (e.target.id === 'pmCheck' || e.target.id === 'pmRefresh') { pmMeTry = 0; pmFetchMe(true);")
# (2) 퀴즈2 카드 안내: 퀴즈1용 문구 대신 퀴즈2 흐름
s = rep(s, "'<p class=\"pm-note\">퀴즈를 마치면 아래에 제출 버튼이 생겨요. 그 버튼으로 크루 웹앱에서 결과를 내면 돼요.</p>'",
        "(t.id === 'q2' ? '<p class=\"pm-note\">크루 웹앱에서 일곱 문장에 답하고 제출하면 끝이에요.</p>' : '<p class=\"pm-note\">퀴즈를 마치면 아래에 제출 버튼이 생겨요. 그 버튼으로 크루 웹앱에서 결과를 내면 돼요.</p>')")
# (3) 조사: 받침 판별
s = rep(s, "const pmKD = d =>", "const pmJO = (w, a, b) => { const c = String(w || '').trim().slice(-1), k = c.charCodeAt(0) - 0xAC00; const has = k >= 0 && k <= 11171 ? k % 28 > 0 : /[013678LMNR]$/i.test(c); return w + (has ? a : b); };\nconst pmKD = d =>")
s = rep(s, "다음 태스크 ${up.title || up.zone || ''}는 ${pmTimeOf(up.id) || '곧'}에 공개돼요.", "다음 태스크 ${pmJO(up.title || up.zone || '', '은', '는')} ${pmTimeOf(up.id) || '곧'}에 공개돼요.")
s = s.replace("Step {내 단계}가 나왔어", "Step {내 단계}(이)가 나왔어")  # 정본(missions.json)이 고쳐지면 할 일 없음
# (4) 라디오·DJ 이름: 프로그램은 '구름다방 라디오', 화자는 '구름다방 DJ'
s = rep(s, "<b>📻 정오의 라디오 · DJ Bee</b>", "<b>📻 구름다방 라디오</b>")
s = rep(s, "정오의 라디오를 들어요</p>", "구름다방 라디오를 들어요</p>")
s = rep(s, "const DEFAULT_RADIO = { title: '정오의 라디오', freq: 'FM 12:00 · 7F 구름다방', label: 'KEP Ambience', dj: 'DJ Bee', now: '안녕하세요. 카카오엔터프라이즈 라디오입니다'",
        "const DEFAULT_RADIO = { title: '구름다방 라디오', freq: 'FM 12:00 · 7F 구름다방', label: 'KEP Ambience', dj: '구름다방 DJ', now: '안녕하세요. 구름다방 라디오입니다'")
s = rep(s, "txt(RADIO.title || '정오의 라디오', 50, 210", "txt(RADIO.title || '구름다방 라디오', 50, 210")
# (5) 내 회차가 아닌 회차 날: 노란 상자·라디오·잠금 표시
s = rep(s, "const pmDayMsg = () => { if (PM_PREVIEW || pmIsSessDay()) return '';",
        "const pmOtherDay = () => !PM_PREVIEW && pmIsSessDay() && !!pmSt.session && pmSt.session !== pmTodayK();\nconst pmMySD = () => pmSt.session ? (+pmSt.session.slice(5, 7)) + '/' + (+pmSt.session.slice(8, 10)) : '';\nconst pmDayMsg = () => { if (PM_PREVIEW || (pmIsSessDay() && !pmOtherDay())) return '';")
s = rep(s, "return `오늘은 회차 날이 아니에요. 과정 후 태스크는 ${pmKD(PM.after_deadline || '')}까지 제출할 수 있어요.`; return `오늘은",
        "return `${pmOtherDay() ? `오늘은 내 회차(${pmMySD()}) 날이 아니에요` : '오늘은 회차 날이 아니에요'}. 과정 후 태스크는 ${pmKD(PM.after_deadline || '')}까지 제출할 수 있어요.`; if (pmOtherDay()) return `오늘은 내 회차(${pmMySD()}) 날이 아니라 당일 태스크가 잠겨 있어요. 내 회차 당일에 열려요.`; return `오늘은")
s = rep(s, "!PM_PREVIEW && !pmIsSessDay() && t.slot !== 'after' ? '회차 당일' : esc(pmTimeOf(t.id) || '미정')",
        "!PM_PREVIEW && (!pmIsSessDay() || pmOtherDay()) && t.slot !== 'after' ? (pmOtherDay() && !(PM.badge || []).includes(t.id) ? '내 회차 당일만' : '회차 당일') : esc(pmTimeOf(t.id) || '미정')")
# (6) GPT: 공통 회차(kep:session)를 pmNormS로 읽음 → '12/15'·'2026-12-15' 모두
s = rep(s, "const k = JSON.parse(localStorage.getItem('kep:session') || 'null'), hit = PM.rounds.current.sessions.find(x => (+x.slice(5, 7)) + '/' + (+x.slice(8, 10)) === k); if (hit) pmAll.session = hit;",
        "const k = JSON.parse(localStorage.getItem('kep:session') || 'null'), hit = pmNormS(k); if (hit) pmAll.session = hit;")
# (7) Claude 3차 QA: 말풍선과 겹치면 카드 받기를 머리 위 대신 머리 옆에
s = rep(s, "if (bl < q.right - fr.left && bl + b.offsetWidth > q.left - fr.left) tp = Math.max(tp, q.bottom - fr.top + 8); } b.style.top = tp + 'px'; }",
        "if (bl < q.right - fr.left && bl + b.offsetWidth > q.left - fr.left && tp < q.bottom - fr.top + 8) { const hc = new THREE.Vector3(p.x, RYAN_EYE * p.scale, p.z).project(camera), he = new THREE.Vector3(p.x + 0.5 * p.scale, RYAN_EYE * p.scale, p.z).project(camera), hw = Math.abs(he.x - hc.x) / 2 * r.width, hy = (1 - hc.y) / 2 * r.height + r.top - fr.top; let lx = x + hw + 8; if (lx + b.offsetWidth > fr.width - 8) lx = x - hw - 8 - b.offsetWidth; b.style.left = Math.max(8, lx) + 'px'; tp = Math.max(tp, q.bottom - fr.top + 8, hy - b.offsetHeight / 2); } } b.style.top = tp + 'px'; }")

# ===== 4-27: 포인트 정책 변경(양 님 11/30, 크루 웹앱 v0.9.15) =====
# 응모권·12/13시 추첨·최종 추첨·티어 없앰 → 30P마다 크루가 크루 웹앱에서 직접 럭키드로우(30P 차감). 수료·뱃지는 제출 기준이라 포인트와 무관
OLD_NOTICE = "회차 당일 12:00와 13:00에 응모권 추첨(커피)이 있습니다. 포인트 10P마다 응모권 1장이 생깁니다. 최종 추첨은 12/15 회차가 끝난 뒤 한 번에 합니다."
NEW_NOTICE = "포인트 30P마다 크루 웹앱에서 럭키드로우를 직접 돌릴 수 있어요(1번에 30P 차감). 구름다방 커피 쿠폰, 카카오프렌즈샵 상품, Something new 중 하나가 나오거나 '다음 기회에!'예요. 12월 22일(화) 밤 11:59까지 돌릴 수 있어요."
s = s.replace(OLD_NOTICE, NEW_NOTICE)  # 정본(missions.json notices)이 고쳐지면 할 일 없음
s = rep(s, "포인트를 모아요 · 10P = 응모권 1장'", "포인트를 모아요 · 30P마다 럭키드로우 1번'")
s = rep(s, "  const tickets = Math.floor(pmSt.done.reduce((s, id) => s + (PM.tasks.find(t => t.id === id)?.points || 0), 0) / 10);\n", "")
s = rep(s, "const draw = n == null || !pmIsSessDay() ? '회차 당일 12:00 · 13:00 추첨' : [720, 780].filter(m => m > n).map(m => `${pmFmt(m)} 추첨까지 ${Math.floor((m - n) / 60) ? Math.floor((m - n) / 60) + '시간 ' : ''}${Math.ceil((m - n) % 60)}분`)[0] || '오늘 추첨 끝 · 최종 추첨은 12/15 회차 뒤';",
        "const draw = pmEnded() ? `럭키드로우는 ${pmKD(PM.after_deadline || '')}에 끝났어요` : `30P마다 크루 웹앱에서 럭키드로우 1번 · ${pmKD(PM.after_deadline || '')}까지 · 수료·뱃지와는 상관없어요`;")
s = rep(s, "`${Number(pmMe.total || 0).toLocaleString()}P · 응모권 ${Number(pmMe.tickets || 0)}장 (크루 웹앱 기준)`",
        "`${Number(pmMe.total || 0).toLocaleString()}P${pmMe.draw ? ` · 남은 ${Number(pmMe.draw.left || 0).toLocaleString()}P · 럭키드로우 ${Number(pmMe.draw.spins || 0)}번 가능` : ''} (크루 웹앱 기준)`")
s = rep(s, "target=\"_blank\" rel=\"noopener\">내 포인트 보기 ↗</a>` : ''}<br>🎟️ ${esc(draw)}", "target=\"_blank\" rel=\"noopener\">내 포인트·럭키드로우 ↗</a>` : ''}<br>🎁 ${esc(draw)}")
s = rep(s, "pmBubble('오늘 태스크를 모두 끝내셨어요! 포인트는 운영 확인 뒤 확정돼요. 다음 회차에서 만나요.')", "pmBubble('오늘 태스크를 모두 끝내셨어요! 포인트 30P마다 크루 웹앱에서 럭키드로우를 돌릴 수 있어요.')")
for bad in ('응모권', '최종 추첨', '13:00 추첨', '브론즈', '실버', '골드', '잔잔바리'):
    assert bad not in s, bad

# ===== 4-28: 로그인 오류 대처 한 줄(양팀 테스트 피드백 12/1) =====
LOGIN_TIP = "‘현재 파일을 열 수 없습니다’가 나오면 시크릿 창(Ctrl/Cmd+Shift+N)에서 회사 계정(kakaoenterprise.com)으로 로그인해 주세요."
s = rep(s, '핸즈온 페이지</a></p>\n', '핸즈온 페이지</a></p>\n    ${PM_FORM[t.id] ? \'<p class="pm-note">' + LOGIN_TIP + '</p>\' : \'\'}\n')
s = rep(s, "CREW_APP + '?cert=1'", "CREW_APP + '?page=cert'")  # 수료증 전용 경로(PDF 파일명 KEP-Certification-2026)
s = rep(s, "<br>🎁 ${esc(draw)}`;", "<br>🎁 ${esc(draw)}${CREW_APP ? '<br><small>" + LOGIN_TIP + "</small>' : ''}`;")

# ===== 4-29: 채점 결과 P 표시(양팀 피드백 #5 ②, 크루 웹앱 v0.9.17 me 응답 tasks[id].done·points) =====
# 수료(라이언 온보딩)·뱃지·수료증은 그대로 submitted 기준. done 필드가 없는 예전 응답은 지금처럼 points만 보여 줌
s = rep(s, "const pmSt = { get session()", "const pmGot = id => { const x = pmSt.done.includes(id) ? pmMe?.tasks?.[id] : null; return !x ? null : x.done === false ? { retry: true, pts: 0 } : { retry: false, pts: x.points != null && x.points !== '' && isFinite(+x.points) ? +x.points : null }; };\nconst pmGotLbl = id => { const g = pmGot(id); return !g ? '제출 확인' : g.retry ? '제출 확인 · 0P (다시 도전 가능)' : g.pts != null ? '제출 확인 · ' + g.pts.toLocaleString() + 'P' : '제출 확인'; };\nconst pmSt = { get session()")
s = rep(s, """const st = pmSt.done.includes(t.id) ? '<em class="ok">제출 확인</em>' :""", """const st = pmSt.done.includes(t.id) ? `<em class="${pmGot(t.id)?.retry ? 'go' : 'ok'}">${esc(pmGotLbl(t.id))}</em>` :""")
s = rep(s, """${done ? `<span class="pm-done">✓ 제출 확인됨${pmMe?.tasks?.[t.id]?.points != null ? ' · ' + esc(String(pmMe.tasks[t.id].points)) + 'P' : ''}</span>` :""", """${done ? (pmGot(t.id)?.retry ? `<span class="pm-wait">${esc(pmGotLbl(t.id))}</span>${PM_FORM[t.id] ? `<button class="primary" id="pmSubmit">크루 웹앱에서 다시 제출 ↗</button><button id="pmCheck">채점 결과 다시 확인</button>` : ''}` : `<span class="pm-done">✓ ${esc(pmGotLbl(t.id))}</span>`) :""")
s = rep(s, "if (st) { g.fillStyle = st === 'done' ? 'rgba(16,163,127,.22)'", "const gt = st === 'done' ? pmGot(t.id) : null;\n    if (st) { g.fillStyle = st === 'done' && !gt?.retry ? 'rgba(16,163,127,.22)'")
s = rep(s, "txt(st === 'done' ? '✓ 제출' :", "txt(st === 'done' ? (gt?.retry ? '↻ 재도전' : gt?.pts != null ? '✓ ' + gt.pts.toLocaleString() + 'P' : '✓ 제출') :")
s = rep(s, "size, st === 'done' ? '#0f7a5f' : '#c2410c', 900, 'right');", "size, st === 'done' && !gt?.retry ? '#0f7a5f' : '#c2410c', 900, 'right');")

# ===== 4-30: 공개 화면 QA 7차(12/1) =====
# (1) 포인트는 채점 통과분만 적립: 통과 전에는 '통과 시 10P', 제출 확인 뒤에는 받은 P
s = rep(s, "function pmTaskPoints(t) {", "const pmPtLabel = t => { const g = typeof pmGot === 'function' ? pmGot(t.id) : null; return g ? (g.retry ? '0P' : g.pts != null ? g.pts.toLocaleString() + 'P' : pmTaskPoints(t)) : t.points == null ? pmTaskPoints(t) : '통과 시 ' + t.points.toLocaleString() + 'P'; };\nfunction pmTaskPoints(t) {")
s = rep(s, '<b class="pm-pt">+${esc(pmTaskPoints(t))}</b>', '<b class="pm-pt">${esc(pmPtLabel(t))}</b>')
s = rep(s, '<b>${esc(pmTaskPoints(t))}</b>', '<b>${esc(pmPtLabel(t))}</b>')
# (2) 390px 모바일: 태스크 패널이 음악 버튼·볼륨을 덮지 않게 도구 줄을 3D 화면 위로
s = rep(s, "margin-top:12px;border-radius:16px;box-shadow:0 0 0 1px var(--k-line,#e5e7eb)}}", "margin-top:12px;border-radius:16px;box-shadow:0 0 0 1px var(--k-line,#e5e7eb)}}\n@media (max-width:600px){.left{display:flex;flex-direction:column}.left>#stage+.tools{order:-1;margin:0 0 10px}}")
# (3)(4) #0 도구 안내 문구
s = rep(s, "길이 제한에 걸리면 1·2·3·5장만 넣습니다.", "길이 제한에 걸리면 0·1·2·5·6장만 넣습니다.")
s = rep(s, " 프로젝트가 없으면 설정 → 개인 맞춤 → 맞춤형 지침에 넣습니다.", "")

# ===== 4-31: 3D 렌더링 최적화 1단계(12/3) — 화질은 그대로 =====
# 측정(M4 Max): 카메라가 바뀔 때마다 장면 전체 레이캐스트 2번(1번 11.1ms), 그림자 매 프레임 갱신(GPU 6.7→4.0ms), 쉬는 화면도 매 프레임 그림
BVH = "vendor/three-mesh-bvh@0.7.8/"
assert os.path.exists(os.path.join(os.path.dirname(OUT), BVH, "build/index.module.js")), "vendor 파일 없음: " + BVH
# (1) 레이캐스트 BVH 가속(결과 동일)
s = rep(s, '"three/addons/":"./' + VEND + 'examples/jsm/"}}', '"three/addons/":"./' + VEND + 'examples/jsm/","three-mesh-bvh":"./' + BVH + 'build/index.module.js"}}')
s = rep(s, "import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';",
        "import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';\n"
        "import { computeBoundsTree, acceleratedRaycast } from 'three-mesh-bvh';\n"
        "THREE.BufferGeometry.prototype.computeBoundsTree = computeBoundsTree; THREE.Mesh.prototype.raycast = acceleratedRaycast; // 카메라 충돌·반투명 레이캐스트 가속(결과 동일)")
s = rep(s, "      const mesh = new THREE.Mesh(geo, MATS[mname] || MATS.wall);\n",
        "      const mesh = new THREE.Mesh(geo, MATS[mname] || MATS.wall); geo.computeBoundsTree();\n")
s = rep(s, "function rebuildPeople() { peopleGroup.clear(); PEOPLE.forEach(p => peopleGroup.add(personMesh(p)));",
        "function rebuildPeople() { peopleGroup.clear(); PEOPLE.forEach(p => peopleGroup.add(personMesh(p))); peopleGroup.traverse(o => { if (o.isMesh && !o.geometry.boundsTree) o.geometry.computeBoundsTree(); });")
# (2) 외곽선(기본 꺼짐)은 켤 때 만듦: 초기화 약 0.5초·정점 36만 개 절약, 레이캐스트 대상에서도 제외
s = rep(s, "let renderer, scene, camera, controls, groups = {}, edgeLines = [], peopleGroup;",
        "let renderer, scene, camera, controls, groups = {}, edgeLines = [], peopleGroup, pendingEdges = [], edgeMat0 = null;")
s = rep(s, "const edgeMat = new THREE.LineBasicMaterial({ color: 0x2b2d30, transparent: true, opacity: 0.28 });",
        "const edgeMat = new THREE.LineBasicMaterial({ color: 0x2b2d30, transparent: true, opacity: 0.28 }); edgeMat0 = edgeMat;")
s = rep(s, "        const e = new THREE.LineSegments(new THREE.EdgesGeometry(geo, 25), edgeMat); e.userData.group = gname; grp.add(e); edgeLines.push(e);",
        "        pendingEdges.push([grp, geo, gname]);")
s = rep(s, "  edgeLines.forEach(e => e.visible = state.edges);",
        "  if (state.edges && pendingEdges.length) { for (const [grp, geo, gname] of pendingEdges) { const e = new THREE.LineSegments(new THREE.EdgesGeometry(geo, 25), edgeMat0); e.userData.group = gname; e.raycast = () => { }; grp.add(e); edgeLines.push(e); } pendingEdges = []; }\n"
        "  edgeLines.forEach(e => e.visible = state.edges);")
# (3) 화면이 바뀔 때만 그림 + 그림자는 물체가 바뀔 때만 + 카메라가 움직이는 동안만 해상도 낮춤
s = rep(s, "  renderer.setSize(w, h); camera.aspect = w / h; applyLens();",
        "  renderer.setSize(w, h); camera.aspect = w / h; applyLens(); window.__gbInvalidate && window.__gbInvalidate();")
s = rep(s, "  camera.updateProjectionMatrix();\n}",
        "  camera.updateProjectionMatrix(); window.__gbInvalidate && window.__gbInvalidate();\n}")
s = rep(s, "  (function loop() { requestAnimationFrame(loop); keyMove(); controls.update(); renderer.render(scene, camera); drawMini(); })();",
"""  // 그리기: 카메라 이동·입력 직후·키 이동 중에만 매 프레임, 그 밖에는 0.5초마다 1번(전광판 글자 갱신 등)
  // 그림자: 인물·그룹 표시가 바뀔 때만 다시 계산. 해상도: 카메라가 움직이는 동안만 최대 1.25배, 멈추면 원래대로
  renderer.shadowMap.autoUpdate = false; renderer.shadowMap.needsUpdate = true;
  const PR_FULL = renderer.getPixelRatio(), PR_MOVE = Math.min(PR_FULL, 1.25);
  let dirty = 2, lastIn = 0, lastDraw = 0, lastMove = -1e9, shadowSig = '';
  window.__gbInvalidate = () => { dirty = 2; };
  const lp = new THREE.Vector3(), lq = new THREE.Quaternion(); // 감속 끝의 아주 작은 움직임은 '움직임'으로 치지 않음(해상도 빨리 복원)
  controls.addEventListener('change', () => { dirty = 2; if (camera.position.distanceTo(lp) > 0.002 || 1 - Math.abs(camera.quaternion.dot(lq)) > 1e-6) lastMove = performance.now(); lp.copy(camera.position); lq.copy(camera.quaternion); });
  for (const ev of ['pointerdown', 'pointerup', 'wheel', 'keydown', 'keyup', 'click', 'input', 'change']) window.addEventListener(ev, () => { lastIn = performance.now(); }, { capture: true, passive: true });
  window.addEventListener('pointermove', e => { if (e.buttons) lastIn = performance.now(); }, { capture: true, passive: true });
  document.addEventListener('visibilitychange', () => { dirty = 2; });
  const sig = () => { let k = (peopleGroup.visible ? 1 : 0) + ':' + Object.values(groups).map(g => g.visible ? 1 : 0).join(''); for (const c of peopleGroup.children) { const p = c.position; k += '|' + (c.visible ? 1 : 0) + p.x.toFixed(3) + ',' + p.y.toFixed(3) + ',' + p.z.toFixed(3) + ',' + c.rotation.y.toFixed(3) + ',' + c.scale.x.toFixed(3) + ',' + c.children.length; } return k; };
  (function loop() { requestAnimationFrame(loop); keyMove(); controls.update(); const now = performance.now();
    const moving = keys.size > 0 || now - lastMove < 200, want = moving ? PR_MOVE : PR_FULL;
    if (renderer.getPixelRatio() !== want) { renderer.setPixelRatio(want); dirty = 2; }
    if (!(dirty > 0 || moving || now - lastIn < 800 || now - lastDraw > 500)) return;
    const k = sig(); if (k !== shadowSig) { shadowSig = k; renderer.shadowMap.needsUpdate = true; }
    renderer.render(scene, camera); drawMini(); lastDraw = now; if (dirty > 0) dirty--; })();""")

# ===== 4-32: 시작 장면(12/4) — 크루 1명이 걸어와 "라이언!" 부르면 라이언이 말없이 커피를 내줌, 카메라 좌우 160도 =====
# 라이언은 말하지 않음(IP 가이드): 말풍선은 크루의 것, 라이언은 몸짓(고개·몸 기울이기·쟁반 내밀기)만
s = rep(s, ".pm-btn[aria-pressed=\"true\"]{background:#1a1a1a;color:#f2c21e}",
        ".pm-btn[aria-pressed=\"true\"]{background:#1a1a1a;color:#f2c21e}\n"
        ".pm-call{position:absolute;left:50%;bottom:18px;transform:translateX(-50%);z-index:7;background:#f2c21e;color:#1a1a1a;border:0;border-radius:999px;padding:12px 28px;font-size:18px;font-weight:700;box-shadow:0 6px 18px rgba(0,0,0,.3);min-height:48px;cursor:pointer;white-space:nowrap}\n@media (max-width:600px){.pm-call{font-size:15px;padding:9px 18px;bottom:12px;min-height:40px}}\n"
        ".pm-call:disabled{opacity:.5;cursor:default}\n"
        ".pm-say{position:absolute;z-index:9;background:#fff;color:#1a1a1a;border-radius:14px;padding:6px 14px;font-weight:700;font-size:17px;box-shadow:0 4px 12px rgba(0,0,0,.25);pointer-events:none;white-space:nowrap}\n"
        ".pm-say::after{content:'';position:absolute;left:50%;bottom:-7px;transform:translateX(-50%);border:7px solid transparent;border-bottom:0;border-top-color:#fff}")
# 라이언 쟁반·머그에 표시(애니메이션에서 찾기 위함). 순서: 팔2, 쟁반, 테두리2, 머그 몸통·커피·손잡이, 접시·케이크
s = rep(s, "  if (serve) {\n    put(cap(0.075, 0.22, fur), -0.2, 0.74, 0.2, 1.45);",
        "  if (serve) { const n0 = g.children.length;\n    put(cap(0.075, 0.22, fur), -0.2, 0.74, 0.2, 1.45);")
s = rep(s, "  } else if (sit) {\n    for (const s of [-1, 1]) { const a = put(cap(0.075, 0.2, fur), s * 0.17, BY + 0.06, BZ + 0.2, 1.25);",
        "    g.children.slice(n0).forEach(m => { m.userData.tray = 1; m.userData.base = m.position.clone(); }); g.children.slice(n0 + 5, n0 + 8).forEach(m => m.userData.mug = 1);\n"
        "  } else if (sit) {\n    for (const s of [-1, 1]) { const a = put(cap(0.075, 0.2, fur), s * 0.17, BY + 0.06, BZ + 0.2, 1.25);")
s = rep(s, '<button id="btnPM" class="pm-btn" aria-pressed="false">🦁 라이언 태스크</button>',
        '<button id="btnPM" class="pm-btn" aria-pressed="false">🦁 라이언 태스크</button><button id="pmCall" class="pm-call" type="button" hidden>🙋 라이언!</button><div id="pmSay" class="pm-say" hidden>라이언!</div>')
s = rep(s, "  $('#btnPM').addEventListener('click', () => pmToggle());",
        "  $('#btnPM').addEventListener('click', () => pmToggle()); $('#pmCall').addEventListener('click', cfServe);")
s = rep(s, "    PEOPLE.forEach(p => { if (p.id === 'B' || p.id === 'C' || p.id === 'D') p._pmHid = p.visible, p.visible = false; }); rebuildPeople();\n",
        "    PEOPLE.forEach(p => { if (p.id === 'B' || p.id === 'C' || p.id === 'D') p._pmHid = p.visible, p.visible = false; }); rebuildPeople();\n"
        "    controls.minAzimuthAngle = -CF_AZ; controls.maxAzimuthAngle = CF_AZ; cfIntro(); // 손님 쪽 정면 기준 좌우 80도씩(총 160도)\n")
s = rep(s, "    PEOPLE.forEach(p => { if ('_pmHid' in p) { p.visible = p._pmHid; delete p._pmHid; } }); rebuildPeople();\n",
        "    PEOPLE.forEach(p => { if ('_pmHid' in p) { p.visible = p._pmHid; delete p._pmHid; } }); rebuildPeople();\n"
        "    controls.minAzimuthAngle = -Infinity; controls.maxAzimuthAngle = Infinity; if (CF.grp) CF.grp.visible = false; $('#pmCall').hidden = true; $('#pmSay').hidden = true;\n")
s = rep(s, "\nfunction pmInit() {", r"""
// ---------- 시작 장면: 크루가 걸어와 "라이언!" → 라이언이 커피를 카운터에 내려놓음 (라이언은 말하지 않음) ----------
const CF = { grp: null, crew: null, mug: null, busy: false, arrived: false, run: 0, home: { x: 80.0, z: 13.6 }, from: { x: 82.4, z: 16.9 } };
const CF_AZ = 80 * Math.PI / 180;
const CF_CAM = { id: 'C-00', group: '구름다방', name: '시작: 크루 어깨너머로 라이언', pos: [78.75, 1.62, 16.4], tgt: [79.45, 1.3, 11.6], mm: 26 };
const cfEase = t => t < 0.5 ? 2 * t * t : 1 - (-2 * t + 2) ** 2 / 2;
const cfMs = ms => matchMedia('(prefers-reduced-motion: reduce)').matches ? 1 : ms;
const cfRyan = () => peopleGroup.children.find(g => g.userData.id === 'A');
function cfAnim(ms, step, run) { return new Promise(res => { const t0 = performance.now(), d = cfMs(ms); (function f() { if (run !== CF.run) return res(false); const k = Math.min(1, (performance.now() - t0) / d); step(k); renderer.shadowMap.needsUpdate = true; window.__gbInvalidate && window.__gbInvalidate(); if (k < 1) requestAnimationFrame(f); else res(true); })(); }); }
function cfMugMesh() { // 라이언 쟁반 위 노란 머그와 같은 모양·크기
  const g = new THREE.Group(), y = new THREE.MeshPhysicalMaterial({ color: 0xf2c21e, roughness: 0.35, clearcoat: 0.7, clearcoatRoughness: 0.18 }), c = new THREE.MeshPhysicalMaterial({ color: 0x3b2416, roughness: 0.3, clearcoat: 0.6, clearcoatRoughness: 0.18 });
  const body = new THREE.Mesh(new THREE.CylinderGeometry(0.042, 0.042, 0.1, 32), y), top = new THREE.Mesh(new THREE.CylinderGeometry(0.038, 0.038, 0.004, 32), c), h = new THREE.Mesh(new THREE.TorusGeometry(0.025, 0.007, 8, 16, Math.PI), y);
  top.position.y = 0.051; h.position.x = -0.042; h.rotation.z = Math.PI / 2;
  [body, top, h].forEach(m => { m.castShadow = true; m.receiveShadow = true; g.add(m); }); g.scale.setScalar(RYAN_SCALE); return g;
}
function cfSay(text = '라이언!') { // 크루 머리 위 말풍선 (크루의 말, 라이언 말 아님)
  const b = $('#pmSay'); b.textContent = text; b.hidden = false; const t0 = performance.now();
  (function f() { if (b.hidden || !CF.crew) return; const v = new THREE.Vector3(CF.crew.position.x, 1.95, CF.crew.position.z).project(camera), r = $('#gl').getBoundingClientRect(), fr = $('#frame').getBoundingClientRect();
    b.style.left = ((v.x + 1) / 2 * r.width + r.left - fr.left - b.offsetWidth / 2) + 'px'; b.style.top = ((1 - v.y) / 2 * r.height + r.top - fr.top - b.offsetHeight - 10) + 'px';
    if (performance.now() - t0 > 1900) { b.hidden = true; return; } requestAnimationFrame(f); })();
}
function cfReset() { // 라이언 자세·머그를 처음 상태로
  const r = cfRyan(); if (r) { r.position.y = 0; r.rotation.x = 0; r.rotation.y = 0; r.children.forEach(m => { if (m.userData.tray) m.position.copy(m.userData.base); if (m.userData.mug) m.visible = true; }); }
  if (CF.mug) { CF.grp.remove(CF.mug); CF.mug = null; }
}
function cfCrewMesh() { // 카카오엔터프라이즈 크루 1명 (키 약 1.74m): 검정 집업 잠바(등판 kakaocloud) + 청바지 + 흰 밑창 운동화. 팔다리는 걸을 때 흔들림
  const g = new THREE.Group(), M = (c, r = 0.85) => new THREE.MeshStandardMaterial({ color: c, roughness: r });
  const skin = M(0xdcb497, 0.55), hair = M(0x1b1512, 0.75), jk = M(0x23262b, 0.82), jkTrim = M(0x15171a, 0.9), jean = M(0x34465e, 0.9), shoe = M(0x2a2a2c, 0.6), sole = M(0xeeeeea, 0.7), zip = M(0x9a9da3, 0.4);
  const add = (par, geo, m, x, y, z, sx = 1, sy = 1, sz = 1, rx = 0, rz = 0) => { const o = new THREE.Mesh(geo, m); o.position.set(x, y, z); o.scale.set(sx, sy, sz); o.rotation.set(rx, 0, rz); o.castShadow = true; o.receiveShadow = true; par.add(o); return o; };
  const sph = (n = 20) => new THREE.SphereGeometry(1, n, Math.round(n * 0.7)), cyl = (a, b, h, n = 18) => new THREE.CylinderGeometry(a, b, h, n);
  const legs = [], arms = [];
  for (const s of [-1, 1]) {
    const L = new THREE.Group(); L.position.set(s * 0.095, 0.9, 0); g.add(L); legs.push(L);      // 고관절 기준
    add(L, cyl(0.078, 0.064, 0.44), jean, 0, -0.22, 0);                                          // 허벅지
    add(L, sph(), jean, 0, -0.44, 0.005, 0.066, 0.07, 0.068);                                    // 무릎
    add(L, cyl(0.064, 0.054, 0.4), jean, 0, -0.64, 0);                                           // 종아리
    add(L, cyl(0.06, 0.062, 0.05), jean, 0, -0.835, 0);                                          // 밑단
    add(L, sph(), shoe, 0, -0.855, 0.04, 0.056, 0.042, 0.135);                                   // 운동화
    add(L, new THREE.BoxGeometry(0.108, 0.022, 0.27), sole, 0, -0.888, 0.04);                    // 흰 밑창
    const A = new THREE.Group(); A.position.set(s * 0.19, 1.375, -0.005); g.add(A); arms.push(A); // 어깨 기준
    add(A, sph(), jk, 0, 0, 0, 0.06, 0.052, 0.066);                                               // 어깨
    add(A, cyl(0.06, 0.052, 0.3), jk, s * 0.02, -0.16, 0, 1, 1, 1, 0, s * 0.1);                   // 위팔
    add(A, sph(), jk, s * 0.035, -0.31, 0.005, 0.052, 0.055, 0.054);                              // 팔꿈치
    add(A, cyl(0.051, 0.046, 0.25), jk, s * 0.04, -0.44, 0.025, 1, 1, 1, -0.12, s * 0.03);        // 아래팔
    add(A, cyl(0.047, 0.047, 0.035), jkTrim, s * 0.042, -0.57, 0.04, 1, 1, 1, -0.12, 0);          // 소매 시보리
    add(A, sph(), skin, s * 0.043, -0.635, 0.05, 0.03, 0.06, 0.042, -0.1, 0);                     // 손
  }
  add(g, sph(), jean, 0, 0.9, 0, 0.158, 0.09, 0.098);                                            // 골반
  // 몸통(잠바): 허리 시보리 → 가슴 → 어깨선으로 좁아지는 회전체, 앞뒤로 납작하게
  const prof = [[0.165, 0.9], [0.176, 0.93], [0.172, 0.98], [0.168, 1.06], [0.176, 1.16], [0.19, 1.26], [0.198, 1.33], [0.19, 1.385], [0.15, 1.43], [0.085, 1.46], [0.06, 1.47]].map(([r, y]) => new THREE.Vector2(r, y));
  const jkD = jk.clone(); jkD.side = THREE.DoubleSide; const torso = add(g, new THREE.LatheGeometry(prof, 32), jkD, 0, 0, 0, 1, 1, 0.64); torso.geometry.computeVertexNormals();
  add(g, cyl(0.168, 0.168, 0.05, 32), jkTrim, 0, 0.925, 0, 1, 1, 0.66);                          // 허리 시보리
  add(g, cyl(0.072, 0.088, 0.065, 24, 1), jk, 0, 1.475, 0.006, 1, 1, 0.9);                       // 세운 깃
  add(g, new THREE.BoxGeometry(0.008, 0.52, 0.006), zip, 0, 1.19, 0.124);                        // 앞 지퍼
  add(g, cyl(0.048, 0.05, 0.09), skin, 0, 1.51, 0);                                              // 목
  add(g, sph(28), skin, 0, 1.625, 0.004, 0.092, 0.118, 0.103);                                   // 머리
  for (const s of [-1, 1]) add(g, sph(), skin, s * 0.09, 1.615, -0.005, 0.016, 0.03, 0.02);      // 귀
  { const dk = M(0x1a1716, 0.5), lip = M(0xa8665c, 0.6); // 얼굴: 눈썹·눈·코·입 (정면에서만 보임)
    for (const s of [-1, 1]) { add(g, new THREE.BoxGeometry(0.028, 0.006, 0.006), hair, s * 0.034, 1.662, 0.092, 1, 1, 1, 0, -s * 0.08); add(g, sph(12), dk, s * 0.033, 1.64, 0.093, 0.009, 0.006, 0.004); }
    add(g, sph(), skin, 0, 1.613, 0.102, 0.011, 0.019, 0.013); add(g, new THREE.BoxGeometry(0.026, 0.004, 0.004), lip, 0, 1.584, 0.094); }
  add(g, sph(28), hair, 0, 1.652, -0.01, 0.098, 0.105, 0.107);                                   // 머리카락(정수리)
  add(g, sph(28), hair, 0, 1.6, -0.038, 0.09, 0.085, 0.078);                                     // 뒷머리(목덜미까지)
  // 등판 글자: kakaocloud (흰 글씨). 등 곡면을 따라 휜 판에 캔버스 글자
  const cv = document.createElement('canvas'); cv.width = 1024; cv.height = 224; const x2 = cv.getContext('2d');
  x2.fillStyle = '#ffffff'; x2.textAlign = 'center'; x2.textBaseline = 'middle'; x2.font = `800 150px ${FONT}`; x2.fillText('kakaocloud', 512, 118);
  const tx = new THREE.CanvasTexture(cv); tx.colorSpace = THREE.SRGBColorSpace; tx.anisotropy = 4;
  const lm = new THREE.MeshStandardMaterial({ map: tx, transparent: true, alphaTest: 0.35, roughness: 0.75, polygonOffset: true, polygonOffsetFactor: -2 });
  const back = (w, h, y, zs) => { const pg = new THREE.PlaneGeometry(w, h, 24, 1), pp = pg.attributes.position, R = 0.188, D = R * 0.64;
    for (let i = 0; i < pp.count; i++) { const x = pp.getX(i); pp.setZ(i, zs * (D * Math.sqrt(Math.max(0, 1 - (x / R) ** 2)) + 0.003)); } pg.computeVertexNormals(); return pg; };
  const t1 = new THREE.Mesh(back(0.3, 0.066, 0, 1), lm); t1.position.y = 1.27; t1.rotation.y = Math.PI; g.add(t1);   // 등판 (카메라 쪽)
  const t2 = new THREE.Mesh(back(0.075, 0.016, 0, 1), lm); t2.position.set(-0.075, 1.3, 0); g.add(t2);                  // 왼쪽 가슴 작은 글자
  t2.geometry.translate(0, 0, 0); { const pp = t2.geometry.attributes.position; for (let i = 0; i < pp.count; i++) { const x = pp.getX(i) - 0.075, R = 0.19, D = R * 0.64; pp.setZ(i, D * Math.sqrt(Math.max(0, 1 - (x / R) ** 2)) + 0.004); } }
  g.userData.legs = legs; g.userData.arms = arms;
  return g;
}
async function cfIntro() {
  const run = ++CF.run; CF.busy = false;
  if (!CF.grp) { CF.grp = new THREE.Group(); CF.grp.name = 'coffeeStart'; scene.add(CF.grp); }
  if (!CF.crew) { CF.crew = cfCrewMesh(); CF.crew.position.set(CF.from.x, 0, CF.from.z); CF.grp.add(CF.crew); }
  CF.grp.visible = true; CF.arrived = false; cfReset();
  const call = $('#pmCall'); call.hidden = false; call.disabled = true;
  applyAngle(CF_CAM);
  const c = CF.crew, dx = CF.home.x - CF.from.x, dz = CF.home.z - CF.from.z, face = Math.atan2(dx, dz);
  const swing = a => { (c.userData.legs || []).forEach((l, i) => l.rotation.x = (i ? -a : a) * 0.42); (c.userData.arms || []).forEach((l, i) => l.rotation.x = (i ? a : -a) * 0.32); };
  if (!await cfAnim(2600, k => { const e = cfEase(k), ph = k * Math.PI * 7, amp = Math.min(1, k * 6, (1 - k) * 5); c.position.set(CF.from.x + dx * e, Math.abs(Math.sin(ph)) * 0.022 * amp, CF.from.z + dz * e); c.rotation.y = face; swing(Math.sin(ph) * amp); }, run)) return;
  if (!await cfAnim(500, k => { c.rotation.y = face + (Math.PI - face) * cfEase(k); c.position.y = 0; swing(0); }, run)) return;
  CF.arrived = true; call.disabled = false;
}
async function cfServe() {
  if (CF.busy || !CF.arrived) return; const r = cfRyan(); if (!r) return;
  const run = CF.run, call = $('#pmCall'); CF.busy = true; call.disabled = true; cfReset(); cfSay('라이언!');
  const turnTo = Math.atan2(CF.home.x - r.position.x, CF.home.z - r.position.z);   // 크루 쪽으로 몸을 살짝 돌림
  await new Promise(res => setTimeout(res, cfMs(500)));
  // 1) 알아듣고 깡총 + 크루 쪽으로 돌아봄
  if (!await cfAnim(700, k => { r.position.y = Math.sin(k * Math.PI) * 0.06; r.rotation.y = turnTo * cfEase(k); }, run)) return;
  // 2) 쟁반을 내밀며 머그를 카운터 위 크루 앞에 내려놓음
  const tray = r.children.filter(m => m.userData.tray), p0 = r.localToWorld(new THREE.Vector3(-0.1, 0.88, 0.42)), p1 = new THREE.Vector3(CF.home.x - 0.14, 1.05 + 0.05 * RYAN_SCALE, 12.62);
  r.children.forEach(m => { if (m.userData.mug) m.visible = false; });
  CF.mug = cfMugMesh(); CF.mug.position.copy(p0); CF.mug.rotation.y = r.rotation.y; CF.grp.add(CF.mug);
  if (!await cfAnim(1500, k => { const e = cfEase(k), w = Math.sin(k * Math.PI); r.rotation.x = w * 0.16; tray.forEach(m => { m.position.z = m.userData.base.z + w * 0.1; });
    CF.mug.position.lerpVectors(p0, p1, e); CF.mug.position.y += Math.sin(e * Math.PI) * 0.12; }, run)) return;
  // 3) 꾸벅 인사하고 제자리로
  if (!await cfAnim(900, k => { r.rotation.x = Math.sin(k * Math.PI) * 0.12; r.rotation.y = turnTo * (1 - cfEase(k)); tray.forEach(m => m.position.z = m.userData.base.z); }, run)) return;
  r.rotation.set(0, 0, 0); r.position.y = 0; CF.busy = false; call.disabled = false; call.textContent = '🙋 라이언! (한 잔 더)';
  pmBubble('라이언이 커피를 내줬어요 ☕ ' + (pmStateMsg() || '라이언 머리 위 카드 배지를 누르면 태스크를 받을 수 있어요.'));
}
function pmInit() {""")

# 5) 남으면 안 되는 것 검사 (코드 주석의 사진 파일 이름 IMG_37xx는 이름만 있고 사진은 없음)
for bad in ("api.openai.com", "api.elevenlabs.io", "oaKey", "elKey", "xi-api-key", "/_blob/2849", "ref/${", "verify", "answers"):
    if bad in s:
        if bad == "ref/${":
            continue  # 겹쳐보기 코드의 템플릿만 남음(REFS가 비어 실제 요청 없음)
        raise SystemExit("남으면 안 되는 문자열: " + bad)
open(OUT, "w", encoding="utf-8").write(s)
print("office-world/gurum/index.html ok", len(src), "->", len(s))
