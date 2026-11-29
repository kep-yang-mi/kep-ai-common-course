# -*- coding: utf-8 -*-
"""missions.json → 실습 페이지(index.html). 실행: python3 build_page.py <출력폴더>"""
import json, os, sys, html
OUT = sys.argv[1] if len(sys.argv) > 1 else "out"
doc = json.load(open(os.path.join(OUT, "missions.json"), encoding="utf-8"))
e = html.escape

TOOL = {
  "q1": ("퀴즈 첫 화면에서 <b>Claude Team</b>을 고르세요. 틀린 문항의 근거 링크는 Claude 공식 도움말입니다.",
         "퀴즈 첫 화면에서 <b>ChatGPT Business</b>를 고르세요. 틀린 문항의 근거 링크는 OpenAI 공식 도움말입니다."),
  "q2": ("요청문은 #0에서 만든 프로젝트 안의 새 채팅에서 써 보세요.", "요청문은 #0에서 만든 프로젝트 안의 새 채팅에서 써 보세요."),
  "m5": ("#0에서 만든 프로젝트에 파일 6개를 올리고 그 안의 새 채팅에서 진행", "#0에서 만든 프로젝트에 파일 6개를 올리고 그 안의 새 채팅에서 진행"),
  "m0": ("왼쪽 <b>Projects</b> → <b>새 프로젝트</b> → <b>지침(Instructions)</b>에 rules.md 본문 붙여넣기 → 그 프로젝트 안에서 새 채팅",
         "왼쪽 <b>프로젝트</b> → <b>새 프로젝트</b> → 프로젝트 설정의 <b>지침</b>에 본문 붙여넣기(또는 설정 → 맞춤형 지침) → 그 프로젝트 안에서 새 채팅"),
  "m1": ("새 채팅 → 입력창 왼쪽 <b>+</b> → <b>파일 업로드</b>로 CSV 첨부",
         "새 채팅 → 입력창 왼쪽 <b>+</b> → <b>파일 추가</b>로 CSV 첨부"),
  "m2": ("왼쪽 <b>Projects</b> → <b>새 프로젝트</b> → <b>지침(Instructions)</b>에 틀 붙여넣기, 양식 파일은 프로젝트 파일로. <b>Customize → Skills</b>가 보이면 스킬로 저장해도 됩니다(회사 설정 확인 전에는 지침으로).",
         "왼쪽 <b>프로젝트</b> → <b>새 프로젝트</b> → 프로젝트 설정의 <b>지침</b>에 틀 붙여넣기, 양식 파일 추가. 또는 <b>GPT 만들기</b>로 저장."),
  "m3": ("파티 대표가 <b>Projects</b>에 새 프로젝트를 만들고 CSV 3개를 프로젝트 파일로 올립니다.",
         "파티 대표가 <b>프로젝트</b>를 만들고 CSV 3개를 파일로 올립니다."),
  "m4": ("메일 요약은 새 채팅에서, 지침 한 줄은 대화 첫 메시지 또는 프로젝트 지침에.",
         "메일 요약은 새 채팅에서, 지침 한 줄은 대화 첫 메시지 또는 프로젝트 지침에."),
  "m6": ("새 채팅 → 입력창 왼쪽 <b>+</b> → <b>파일 업로드</b>로 파일 3개 첨부. 교차 확인은 새 채팅 또는 Gemini에서 같은 요청문으로.",
         "새 채팅 → 입력창 왼쪽 <b>+</b> → <b>파일 추가</b>로 파일 3개 첨부. 교차 확인은 새 채팅 또는 Gemini에서 같은 요청문으로."),
  "m7": ("새 채팅 → <b>+</b> → <b>파일 업로드</b>로 사진 6장을 한 번에 첨부. 결과 표는 'CSV로 줘'라고 하면 내려받을 수 있습니다.",
         "새 채팅 → <b>+</b> → <b>파일 추가</b>로 사진 6장을 한 번에 첨부. 결과 표는 'CSV로 줘'라고 하면 내려받을 수 있습니다."),
  "m8": ("파일 3개 첨부 후 새 채팅에서 진행 → 완성되면 <b>Projects</b> → <b>새 프로젝트</b> → <b>지침(Instructions)</b>에 요청문을 저장(스킬이 보이면 스킬로).",
         "파일 3개 첨부 후 새 채팅에서 진행 → 완성되면 <b>프로젝트</b> 설정의 <b>지침</b>에 저장, 또는 <b>GPT 만들기</b>."),
  "m9": ("새 채팅에 리뷰 기준 파일 첨부 → 요청문 아래에 내 업무 틀 붙여 넣기. 고친 틀은 원래 프로젝트 지침에 덮어쓰기.",
         "새 채팅에 리뷰 기준 파일 첨부 → 요청문 아래에 내 업무 틀 붙여 넣기. 고친 틀은 원래 프로젝트 지침이나 GPT에 덮어쓰기."),
  "m10": ("매일 회사 계정의 Claude에서. 1일차 파일 업로드, 2일차 사진 업로드, 3일차 <b>Projects</b> 지침, 5일차 스킬(또는 프로젝트) 저장.",
          "매일 회사 계정의 ChatGPT에서. 1일차 파일 추가, 2일차 사진 추가, 3일차 <b>프로젝트</b> 지침, 5일차 <b>GPT 만들기</b>(또는 프로젝트) 저장."),
}

def card(m):
  if m.get("files_by_session"):
    files = "".join(f'<li class="muted">{e(k[5:].replace("-", "/"))} 회차: ' + " · ".join(f'<a href="{e(f)}" download>{e(os.path.basename(f))}</a>' for f in v) + "</li>" for k, v in m["files_by_session"].items())
  else:
    files = "".join(f'<li><a href="{e(f)}" download>⬇ {e(os.path.basename(f))}</a></li>' for f in m["files"]) or '<li class="muted">내려받을 파일 없음</li>'
  if m.get("files_variant"):
    files += '<li class="muted">★3 변형: ' + " · ".join(f'<a href="{e(f)}" download>{e(os.path.basename(f))}</a>' for f in m["files_variant"]) + "</li>"
  steps = "".join(f"<li>{e(s)}</li>" for s in m["steps"])
  subs = "".join(f'<li><span class="qk">{e(q["key"])}</span>{e(q["question"])}' + (f' <span class="muted">({e(" / ".join(q["options"]))})</span>' if q.get("options") else "") + '</li>' for q in m["submit"])
  learn = "".join(f'<span class="tag">{e(x)}</span>' for x in m["learn"])
  c, g = TOOL[m["id"]]
  extra = ""
  if m.get("variant"):
    extra += f'<p class="muted"><b>{e(m["variant"]["title"])}</b>: {e(m["variant"]["question"])}</p>'
  if m.get("form_url"):
    extra += f'<p class="ok"><a href="{e(m["form_url"])}" target="_blank" rel="noopener">▶ 진단 퀴즈 열기</a></p>'
  if m.get("principles"):
    extra += "<p><b>AXS 다섯 원칙</b></p><ol>" + "".join(f"<li>{e(x)}</li>" for x in m["principles"]) + "</ol>"
  if m.get("rule_questions"):
    extra += "<p><b>규정 질문 3개</b></p><ol>" + "".join(f"<li>{e(q)}</li>" for q in m["rule_questions"]) + "</ol>"
  if m.get("artifact"):
    extra += f'<p class="ok">가져갈 산출물: {e(m["artifact"])}</p>'
  return f"""
<section class="card" id="{m['id']}">
  <div class="mhead"><span class="zone">{e(m['zone'])}</span><h2>{e(m['title'])}</h2></div>
  <p class="meta"><b>{e(doc.get('course_rules', {}).get('slots', {}).get(m.get('slot', ''), ''))}</b> · {e(m['skill'])} · {e(m['form'])} · {m['minutes']}분 · {'★'*m['stars']} · {m.get('points', '')}P</p>
  <p class="ok">{e(m.get('benefit', ''))}</p>
  {f'<p><a href="tutorial/{e(m["id"])}.html" style="display:inline-block;background:#2563eb;color:#fff;font-weight:700;border-radius:10px;padding:6px 14px;text-decoration:none">▶ 단계별 튜토리얼로 따라 하기</a></p>' if m.get('tutorial') else ''}
  <blockquote class="vj"><span>AI VJ</span>{e(m['vj_intro'])}</blockquote>
  <h3>파일</h3><ul class="files">{files}</ul>
  <h3>진행</h3><ol>{steps}</ol>
  <div class="toolbox"><span class="only-claude"><b>Claude</b> {c}</span><span class="only-chatgpt"><b>ChatGPT</b> {g}</span></div>
  <h3>복사해서 쓰는 요청문</h3>
  <div class="copybox"><button type="button">복사</button><pre>{e(m['prompt_template'])}</pre></div>
  {extra}
  <h3>제출</h3><ul class="submit">{subs}</ul>
  <p class="hint">VJ 힌트: {e(m['vj_hint'])}</p>
  <div class="tags">{learn}</div>
</section>"""

nav = "".join(f'<a href="#{m["id"]}">{e(m["zone"])} {e(m["title"][:14])}…</a>' for m in doc["missions"])
page = f"""<!doctype html>
<html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>KEP AI 플레이북 핸즈온</title>
<style>
:root{{--ink:#111827;--muted:#4b5563;--line:#e5e7eb;--bg:#f5f7fb;--card:#fff;--navy:#0f172a;--blue:#2563eb;--teal:#0f766e;--amber:#b45309;--amber-soft:#fffbeb}}
*{{box-sizing:border-box}}body{{margin:0;font-family:Pretendard,-apple-system,"Apple SD Gothic Neo","Malgun Gothic",sans-serif;color:var(--ink);background:var(--bg);line-height:1.7;font-size:16px}}
.wrap{{max-width:960px;margin:0 auto;padding:0 16px}}
header{{position:sticky;top:0;z-index:5;background:rgba(255,255,255,.97);border-bottom:1px solid var(--line)}}
.top{{display:flex;justify-content:space-between;align-items:center;gap:12px;height:60px}}
.brand{{font-weight:800}}.brand small{{color:var(--muted);font-weight:500;margin-left:6px}}
.toolsw{{display:flex;gap:4px;background:#f1f5f9;border:1px solid var(--line);border-radius:999px;padding:4px}}
.toolsw button{{border:0;background:none;padding:6px 14px;border-radius:999px;font:inherit;font-size:14px;cursor:pointer;color:var(--muted)}}
.toolsw button.on{{background:var(--navy);color:#fff}}
nav{{display:flex;gap:6px;overflow-x:auto;padding:8px 0}}nav a{{font-size:14px;color:var(--muted);text-decoration:none;white-space:nowrap;padding:4px 10px;border-radius:8px}}nav a:hover{{background:#eef2f7}}
.hero{{background:linear-gradient(135deg,#0f172a,#1e3a8a);color:#fff;border-radius:20px;padding:30px;margin:24px 0}}
.hero h1{{margin:0 0 8px;font-size:28px;line-height:1.35}}.hero p{{margin:4px 0;color:#dbeafe}}
.warn{{background:var(--amber-soft);border:1px solid #fde68a;border-radius:14px;padding:14px 16px;margin-bottom:20px;color:#78350f}}
.card{{background:var(--card);border:1px solid var(--line);border-radius:18px;padding:24px;margin-bottom:22px}}
.mhead{{display:flex;align-items:center;gap:10px}}.mhead h2{{margin:0;font-size:22px}}
.zone{{background:var(--navy);color:#fff;font-weight:800;border-radius:8px;padding:2px 10px}}
.meta{{color:var(--muted);margin:6px 0 12px}}
.vj{{margin:0 0 14px;background:#eff6ff;border-left:4px solid var(--blue);border-radius:10px;padding:12px 14px}}.vj span{{display:inline-block;font-size:12px;font-weight:800;color:var(--blue);margin-right:8px}}
h3{{font-size:16px;margin:18px 0 6px}}ol,ul{{margin:0;padding-left:22px}}
.files{{list-style:none;padding:0;display:flex;flex-wrap:wrap;gap:8px}}.files a{{display:inline-block;border:1px solid var(--line);border-radius:10px;padding:4px 10px;text-decoration:none;color:var(--blue);font-size:14px}}
.toolbox{{margin-top:12px;background:#f8fafc;border:1px dashed #cbd5e1;border-radius:12px;padding:10px 14px;font-size:15px}}
body[data-tool=claude] .only-chatgpt,body[data-tool=chatgpt] .only-claude{{display:none}}
.copybox{{position:relative}}.copybox pre{{white-space:pre-wrap;background:#0f172a;color:#e2e8f0;border-radius:12px;padding:14px;font-size:14px;margin:0}}
.copybox button{{position:absolute;top:8px;right:8px;border:0;border-radius:8px;padding:4px 10px;cursor:pointer}}
.submit{{list-style:none;padding:0}}.submit li{{border:1px solid var(--line);border-radius:10px;padding:8px 12px;margin-bottom:6px}}
.qk{{font-family:ui-monospace,Menlo,monospace;font-size:12px;color:var(--muted);margin-right:8px}}
.hint{{color:var(--teal);font-size:15px}}.ok{{color:var(--teal);font-weight:700}}.muted{{color:var(--muted)}}
.tags{{display:flex;flex-wrap:wrap;gap:6px;margin-top:10px}}.tag{{font-size:13px;background:#f1f5f9;border-radius:999px;padding:2px 10px}}
footer{{color:var(--muted);font-size:14px;padding:20px 0 40px}}
@media (max-width:600px){{.hero{{padding:22px}}.hero h1{{font-size:22px}}.card{{padding:18px}}.brand small{{display:none}}}}
</style></head>
<body data-tool="claude">
<header><div class="wrap"><div class="top"><div class="brand">KEP AI 플레이북 <small>시작편 · 핸즈온</small></div>
<div class="toolsw"><button data-set="claude">Claude</button><button data-set="chatgpt">ChatGPT</button></div></div>
<nav>{nav}</nav></div></header>
<main class="wrap">
<div class="hero"><h1>우리 팀의 손 많이 가는 일,<br>AI로 한 번 풀어 보기</h1>
<p>장소: {e(doc['place'])} · 기본 설정 3분 → 개인 태스크 2개 → 파티 태스크 2개 · 기준일 {e(doc['base_date'])} 고정</p>
<p>위쪽에서 내 도구를 고르면 메뉴 안내가 그 도구 기준으로 바뀝니다. 내용과 정답은 같습니다.</p></div>
<div class="warn" style="background:#eff6ff;border-color:#bfdbfe;color:#1e3a8a">📌 {'<br>'.join(e(x) for x in doc.get('notices', []))}</div>
<div class="warn" style="background:#f0fdf4;border-color:#bbf7d0;color:#14532d">🧭 실습 60분 길잡이: 기본 3개(수료) 다음, <b>개인</b>은 m6 실수 찾기 → 개인 실습 1개, <b>파티</b>는 파티 실습 1개(온라인은 소회의실).<br>🎓 수료: {e(doc.get('course_rules', {}).get('certificate', {}).get('rule', ''))} (= 라이언 온보딩 100%, 실습은 보너스)<br>🏅 뱃지: {e(doc.get('course_rules', {}).get('badge', {}).get('rule', ''))}</div>
<div class="warn">⚠️ {e(doc['note'])} 메뉴 이름은 화면 업데이트나 회사 설정에 따라 조금 다를 수 있습니다.</div>
{''.join(card(m) for m in doc['missions'])}
<footer>v{e(doc['version'])} 초안 · 모든 데이터는 가상이며 실제 구성원·고객·계약과 무관합니다. 정답은 진행자만 가지고 있습니다.</footer>
</main>
<script>
(function(){{var t='claude';try{{t=localStorage.getItem('tool')||t}}catch(e){{}}
function set(v){{document.body.setAttribute('data-tool',v);try{{localStorage.setItem('tool',v)}}catch(e){{}}
document.querySelectorAll('.toolsw button').forEach(function(b){{b.classList.toggle('on',b.dataset.set===v)}})}}
document.querySelectorAll('.toolsw button').forEach(function(b){{b.onclick=function(){{set(b.dataset.set)}}}});set(t);
document.querySelectorAll('.copybox').forEach(function(x){{var b=x.querySelector('button'),p=x.querySelector('pre');
b.onclick=function(){{var s=p.innerText;var ok=function(){{b.textContent='복사됨';setTimeout(function(){{b.textContent='복사'}},1500)}};
if(navigator.clipboard&&window.isSecureContext){{navigator.clipboard.writeText(s).then(ok)}}else{{var a=document.createElement('textarea');a.value=s;document.body.appendChild(a);a.select();document.execCommand('copy');a.remove();ok()}}}}}})}})();
</script></body></html>"""
open(os.path.join(OUT, "index.html"), "w", encoding="utf-8").write(page)
print("page ok", len(page))
