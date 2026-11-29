# -*- coding: utf-8 -*-
"""missions.json의 tutorial 칸 → 태스크별 셀프 핸즈온 페이지(tutorial/<id>.html). 실행: python3 build_tutorial.py <출력폴더>
외부 라이브러리·3D 없이 정적 HTML 한 장으로 열린다(사내망·그래픽 꺼진 PC 대비)."""
import json, os, sys, html
OUT = sys.argv[1] if len(sys.argv) > 1 else "out"
doc = json.load(open(os.path.join(OUT, "missions.json"), encoding="utf-8"))
CREW = "https://script.google.com/a/macros/kakaoenterprise.com/s/AKfycbwcq3kTbQgNlpWYSFAQ3av_GXCC9b4Gm0dyhC8Fhi2yfjfjRZ2DaMNmVBEBq1PwPPPD/exec"
e = html.escape
byid = {m["id"]: m for m in doc["missions"]}
slots = doc.get("course_rules", {}).get("slots", {})
os.makedirs(os.path.join(OUT, "tutorial"), exist_ok=True)

CSS = """
:root{--ink:#111827;--muted:#4b5563;--line:#e5e7eb;--bg:#f5f7fb;--card:#fff;--navy:#0f172a;--blue:#2563eb;--blue-soft:#eff6ff;--green:#0f766e;--green-soft:#f0fdfa;--amber:#92400e;--amber-soft:#fffbeb;--code:#0f172a;--codeink:#e2e8f0}
@media (prefers-color-scheme:dark){:root:not([data-theme=light]){--ink:#e5e7eb;--muted:#9ca3af;--line:#334155;--bg:#0b1120;--card:#111827;--navy:#e5e7eb;--blue:#60a5fa;--blue-soft:#172554;--green:#34d399;--green-soft:#052e24;--amber:#fbbf24;--amber-soft:#2a1d05;--code:#020617}}
*{box-sizing:border-box}body{margin:0;font-family:Pretendard,-apple-system,"Apple SD Gothic Neo","Malgun Gothic",sans-serif;color:var(--ink);background:var(--bg);line-height:1.7;font-size:16px}
.wrap{max-width:860px;margin:0 auto;padding:0 16px}
header{position:sticky;top:0;z-index:5;background:var(--card);border-bottom:1px solid var(--line)}
.top{display:flex;justify-content:space-between;align-items:center;gap:10px;min-height:56px}
.top a{color:var(--muted);text-decoration:none;font-size:14px}
.toolsw{display:flex;gap:4px;border:1px solid var(--line);border-radius:999px;padding:3px}
.toolsw button{border:0;background:none;padding:5px 12px;border-radius:999px;font:inherit;font-size:14px;cursor:pointer;color:var(--muted)}
.toolsw button.on{background:var(--blue);color:#fff}
.chips{display:flex;gap:6px;overflow-x:auto;padding:8px 0}
.chips a{white-space:nowrap;font-size:14px;text-decoration:none;color:var(--muted);border:1px solid var(--line);border-radius:999px;padding:3px 12px}
.chips a b{color:var(--blue);margin-right:4px}
h1{font-size:28px;line-height:1.35;margin:28px 0 8px}
.lead{color:var(--muted);margin:0 0 16px}
.summary{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:10px;margin:16px 0 8px}
.summary div{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:10px 14px;font-size:15px}
.summary span{display:block;font-size:13px;color:var(--muted)}
.ryan{background:var(--blue-soft);border-left:4px solid var(--blue);border-radius:12px;padding:12px 16px;margin:14px 0}
section.part{margin:34px 0}
.ph{display:flex;align-items:center;gap:12px;margin-bottom:10px}
.num{flex:none;width:40px;height:40px;border-radius:12px;background:var(--navy);color:var(--bg);display:grid;place-items:center;font-weight:800;font-size:20px}
.ph h2{margin:0;font-size:21px}.ph small{color:var(--muted);font-weight:500;margin-left:6px}
.card{background:var(--card);border:1px solid var(--line);border-radius:16px;padding:18px 20px;margin-bottom:14px}
.step h3{margin:0 0 8px;font-size:17px}.step h3 em{font-style:normal;color:var(--blue);margin-right:6px}
.step h3 .opt{font-size:12px;color:var(--muted);border:1px solid var(--line);border-radius:999px;padding:1px 8px;margin-left:6px;font-weight:500}
.step ul{margin:0 0 8px;padding-left:20px}
.where{background:var(--bg);border:1px dashed var(--line);border-radius:10px;padding:8px 12px;margin:6px 0 8px;font-size:15px}
body[data-tool=claude] .only-chatgpt,body[data-tool=chatgpt] .only-claude{display:none}
.copy{position:relative;margin:8px 0}.copy pre{white-space:pre-wrap;background:var(--code);color:var(--codeink);border-radius:12px;padding:14px 14px 14px;margin:0;font-size:14px}
.copy button{position:absolute;top:8px;right:8px;border:0;border-radius:8px;padding:4px 10px;cursor:pointer;font:inherit;font-size:13px}
.check{background:var(--green-soft);color:var(--green);border-radius:10px;padding:8px 12px;margin:8px 0 0;font-weight:600}
.warn{background:var(--amber-soft);color:var(--amber);border-radius:10px;padding:8px 12px;margin:8px 0 0}
details{margin-top:8px;border:1px solid var(--line);border-radius:10px;padding:6px 12px}details summary{cursor:pointer;color:var(--blue)}
.prog{font-size:14px;color:var(--muted);margin:0 0 8px}.prog b{color:var(--green)}
.todo{list-style:none;padding:0;margin:0}.todo li{margin:6px 0}.todo label{display:flex;gap:10px;align-items:flex-start;cursor:pointer}
.todo input{width:20px;height:20px;margin-top:3px;accent-color:var(--green)}
.files{display:flex;flex-wrap:wrap;gap:8px;margin:8px 0 0;padding:0;list-style:none}.files a{display:inline-block;border:1px solid var(--line);border-radius:10px;padding:4px 10px;text-decoration:none;color:var(--blue);font-size:14px}
table{border-collapse:collapse;width:100%;font-size:14px}th,td{border:1px solid var(--line);padding:6px 8px;text-align:left}th{background:var(--bg)}
.tablewrap{overflow-x:auto}
.chat p{margin:6px 0;padding:8px 12px;border-radius:12px;max-width:90%}.chat .me{background:var(--blue-soft);margin-left:auto}.chat .ai{background:var(--bg)}
.chat p b{display:block;font-size:12px;color:var(--muted)}
.submit{list-style:none;padding:0;margin:0 0 12px}.submit li{border:1px solid var(--line);border-radius:10px;padding:8px 12px;margin-bottom:6px}
.btn{display:inline-block;background:var(--blue);color:#fff;text-decoration:none;font-weight:700;border-radius:12px;padding:10px 18px}
.wrapup{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:10px}
.wrapup div{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:14px}.wrapup span{display:block;font-size:13px;color:var(--muted)}
.next{margin:18px 0 48px}.next a{color:var(--blue);font-weight:700}
.note{font-size:14px;color:var(--muted)}
@media (max-width:600px){h1{font-size:23px}.card{padding:14px}}
"""

JS = """
var KEY='kep-tut-'+document.body.dataset.id;
function get(k){try{return localStorage.getItem(k)}catch(e){return null}}function put(k,v){try{localStorage.setItem(k,v)}catch(e){}}
function tool(v){document.body.dataset.tool=v;put('kep-tool',v);document.querySelectorAll('.toolsw button').forEach(function(b){b.classList.toggle('on',b.dataset.set===v)})}
document.querySelectorAll('.toolsw button').forEach(function(b){b.onclick=function(){tool(b.dataset.set)}});tool(get('kep-tool')||'claude');
document.querySelectorAll('.copy').forEach(function(x){var b=x.querySelector('button'),p=x.querySelector('pre');b.onclick=function(){
 var t=p.innerText;(navigator.clipboard?navigator.clipboard.writeText(t):Promise.reject()).then(function(){b.textContent='복사됨'},function(){var r=document.createRange();r.selectNodeContents(p);var s=getSelection();s.removeAllRanges();s.addRange(r);b.textContent='선택됨 · Ctrl+C'});setTimeout(function(){b.textContent='복사'},1600)}});
document.querySelectorAll('.todo').forEach(function(ul){var key=KEY+'-'+ul.dataset.k,saved={};try{saved=JSON.parse(get(key)||'{}')}catch(e){}
 var boxes=ul.querySelectorAll('input'),out=document.getElementById('prog-'+ul.dataset.k);
 function upd(){var n=0;boxes.forEach(function(c,i){if(c.checked)n++;saved[i]=c.checked});out.innerHTML='<b>'+n+' / '+boxes.length+'</b> 완료';put(key,JSON.stringify(saved))}
 boxes.forEach(function(c,i){c.checked=!!saved[i];c.onchange=upd});upd()});
"""

def where(by):
    return (f'<div class="where only-claude"><b>Claude</b> · {by["claude"]}</div>'
            f'<div class="where only-chatgpt"><b>ChatGPT</b> · {by["chatgpt"]}</div>')

def copybox(t):
    return f'<div class="copy"><button type="button">복사</button><pre>{e(t)}</pre></div>'

def preview(p):
    if p["kind"] == "table":
        body = "<tr>" + "".join(f"<th>{e(h)}</th>" for h in p["head"]) + "</tr>" + "".join("<tr>" + "".join(f"<td>{e(c)}</td>" for c in r) + "</tr>" for r in p["rows"])
        inner = f'<div class="tablewrap"><table>{body}</table></div>'
    else:
        inner = '<div class="chat">' + "".join(f'<p class="{"me" if who == "나" else "ai"}"><b>{e(who)}</b>{e(t)}</p>' for who, t in p["lines"]) + "</div>"
    return f'<div class="card"><p class="note" style="margin-top:0">{e(p["caption"])}</p>{inner}</div>'

def page(m):
    t = m["tutorial"]
    if m.get("files_by_session"):
        files = "".join(f'<li style="flex-basis:100%"><b>{e(k[5:].replace("-", "/"))} 회차</b> · ' + " ".join(f'<a href="../{e(f)}" download>⬇ {e(os.path.basename(f))}</a>' for f in v) + "</li>" for k, v in m["files_by_session"].items())
    else:
        files = "".join(f'<li><a href="../{e(f)}" download>⬇ {e(os.path.basename(f))}</a></li>' for f in m["files"])
    prep = "".join(f'<li><label><input type="checkbox"><span>{x}</span></label></li>' for x in t["prep"])
    steps = ""
    for i, s in enumerate(t["steps"], 1):
        body = ""
        if s.get("by_tool"): body += where(s["by_tool"])
        if s.get("do"): body += "<ul>" + "".join(f"<li>{x}</li>" for x in s["do"]) + "</ul>"
        if s.get("copy"): body += copybox(s["copy"])
        if s.get("check"): body += f'<p class="check">✅ 확인: {e(s["check"])}</p>'
        if s.get("warn"): body += f'<p class="warn">⚠ 주의: {e(s["warn"])}</p>'
        if s.get("tip"): body += f'<details><summary>💡 {e(s["tip"]["q"])}</summary><p>{e(s["tip"]["a"])}</p></details>'
        opt = '<span class="opt">선택</span>' if s.get("optional") else ""
        steps += f'<div class="card step"><h3><em>Step {i}</em>{e(s["title"])}{opt}</h3>{body}</div>'
    todo = "".join(f'<li><label><input type="checkbox"><span>{e(x)}</span></label></li>' for x in t["checklist"])
    subs = "".join(f'<li>{e(q["question"])}' + (f' <span class="note">({e(" / ".join(q["options"]))})</span>' if q.get("options") else "") + "</li>" for q in m["submit"])
    w = t["wrapup"]; nx = byid.get(t.get("next"))
    nxt = f'<p class="next">다음 태스크 → <a href="{e(nx["id"])}.html">{e(nx["title"])}</a></p>' if nx and nx.get("tutorial") else (f'<p class="next">다음 태스크: {e(nx["title"])}</p>' if nx else "")
    mins = m["minutes"]
    return f"""<!doctype html>
<html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(m['title'])}</title><style>{CSS}</style></head>
<body data-tool="claude" data-id="{e(m['id'])}">
<header><div class="wrap"><div class="top"><a href="../index.html">← 태스크 목록</a>
<div class="toolsw"><button data-set="claude">Claude</button><button data-set="chatgpt">ChatGPT</button></div></div>
<nav class="chips"><a href="#p0"><b>0</b>준비</a><a href="#p1"><b>1</b>오늘 만드는 것</a><a href="#p2"><b>2</b>따라 하기</a><a href="#p3"><b>3</b>확인·제출</a><a href="#p4"><b>4</b>마무리</a></nav></div></header>
<main class="wrap">
<h1>{e(m['title'])}</h1>
<p class="lead">{e(t['goal'])}</p>
<div class="summary"><div><span>⏱ 소요 시간</span>약 {mins}분</div><div><span>👥 형태</span>{e(m['form'])}</div><div><span>🗂 구분</span>{e(slots.get(m.get('slot', ''), ''))}</div><div><span>🎁 포인트</span>{m.get('points', '')}P</div></div>
<div class="ryan">📻 {e(m['vj_intro'])}</div>

<section class="part" id="p0"><div class="ph"><div class="num">0</div><h2>준비</h2></div>
<div class="card"><p class="prog" id="prog-prep"></p><ul class="todo" data-k="prep">{prep}</ul>{'<ul class="files">' + files + '</ul>' if files else ''}{f'<p><a class="btn" href="{e(m["form_url"])}" target="_blank" rel="noopener">▶ 진단 퀴즈 열기</a></p>' if m.get('form_url') else ''}
<p class="note">모든 실습 파일은 가상 데이터예요. 실제 사내 자료나 개인정보는 올리지 마세요.</p></div></section>

<section class="part" id="p1"><div class="ph"><div class="num">1</div><h2>오늘 만드는 것</h2></div>
{preview(t['preview'])}
<p class="note">이 태스크에서 익히는 것: {e(', '.join(m.get('learn', [])))}</p></section>

<section class="part" id="p2"><div class="ph"><div class="num">2</div><h2>따라 하기</h2></div>{steps}</section>

<section class="part" id="p3"><div class="ph"><div class="num">3</div><h2>확인하고 제출</h2></div>
<div class="card"><p class="prog" id="prog-done"></p><ul class="todo" data-k="done">{todo}</ul></div>
<div class="card"><p style="margin-top:0"><b>크루 웹앱에 이것을 적어 내요</b></p><ul class="submit">{subs}</ul>
<a class="btn" href="{CREW}?task={e(m['id'])}" target="_blank" rel="noopener">크루 웹앱에서 제출하기 ↗</a>
<p class="note">제출 화면 첫 질문에서 내 참가 회차(12/10 또는 12/15)를 고르세요. 회사 계정으로 로그인한 브라우저에서 열려요.</p></div></section>

<section class="part" id="p4"><div class="ph"><div class="num">4</div><h2>마무리</h2></div>
<div class="wrapup"><div><span>🧩 만든 것</span>{e(w['made'])}</div><div><span>🧠 배운 기능</span>{e(w['learned'])}</div><div><span>🏢 현업에서는</span>{e(w['use'])}</div></div>
{nxt}</section>
</main><script>{JS}</script></body></html>"""

n = 0
for m in doc["missions"]:
    if m.get("tutorial"):
        open(os.path.join(OUT, "tutorial", m["id"] + ".html"), "w", encoding="utf-8").write(page(m)); n += 1
print("tutorials:", n)
