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

# 4-3) 크루 화면 검토 반영(GPT 검토 11/29, 직접 확인함)
#  (a) 회차별 기록: 12/10·12/15 각각 받은 태스크·열어 본 제출 페이지를 따로 저장. 잠금은 '내가 고른 회차의 당일'에만 풀림
#  (b) 제출: 크루 웹앱(제출 페이지)을 여는 것만으로는 완료가 아님. '제출 페이지 열림 · 확인 대기'로 두고,
#      완료·포인트는 크루 웹앱 ?type=me(JSONP, 회사 계정 로그인, 본인 것만)가 submitted라고 할 때만 표시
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
s = s.replace(".pm-wait{", ".pm-prev{background:#e8f4ff!important;color:#1f5fa8}.pm-wait{", 1)

# 5) 남으면 안 되는 것 검사 (코드 주석의 사진 파일 이름 IMG_37xx는 이름만 있고 사진은 없음)
for bad in ("api.openai.com", "api.elevenlabs.io", "oaKey", "elKey", "xi-api-key", "/_blob/2849", "ref/${", "verify", "answers"):
    if bad in s:
        if bad == "ref/${":
            continue  # 겹쳐보기 코드의 템플릿만 남음(REFS가 비어 실제 요청 없음)
        raise SystemExit("남으면 안 되는 문자열: " + bad)
open(OUT, "w", encoding="utf-8").write(s)
print("office-world/gurum/index.html ok", len(src), "->", len(s))
