# -*- coding: utf-8 -*-
"""저장소 안 정본으로 participant-mode.js·point-tasks.html의 내장 데이터만 다시 채운다.
읽는 파일: handson/missions.json, office-world/participant/tasks-catalog.json, points/points-1기.json
실행(저장소 루트에서): python3 office-world/participant/build_pm_repo.py
정답·채점(verify, answers, facilitator)은 읽지도 넣지도 않는다."""
import json, os, re
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
J = lambda p: json.load(open(os.path.join(R, p), encoding="utf-8"))
src, CAT, pts = J("handson/missions.json"), J("office-world/participant/tasks-catalog.json"), J("points/points-1기.json")
keep = ["slot","points","basic","boss","files_by_session","benefit","round","form_url","principles","id","zone","title","skill","form","minutes","stars","vj_intro","vj_hint","files","steps","prompt_template","learn","artifact","rule_questions"]
ms = []
for m in src["missions"]:
    x = {k: m[k] for k in keep if k in m}
    x["submit"] = [dict({"key": q["key"], "question": q["question"], "type": q["type"]}, **({"options": [str(o) for o in q["options"]]} if isinstance(q.get("options"), list) else {})) for q in m.get("submit", [])]
    if x.get("form_url") and not re.match(r"^https://(docs\.google\.com/forms/|forms\.gle/|kep-yang-mi\.github\.io/kep-ai-common-course/)", x["form_url"]):
        x["form_url"] = None
    ms.append(x)
P = {t["id"]: t for t in pts["tasks"]}
T = [{k: v for k, v in dict(id=m["id"], source=m["id"], points=P.get(m["id"], {}).get("points", m.get("points", 0)), submitUrl=P.get(m["id"], {}).get("submitUrl")).items() if v is not None} for m in ms]
PT = {x["id"]: x["points"] for x in T}
mm = {m["id"]: m for m in ms}
for t in CAT["tasks"]:
    m = mm.get(t.get("mission"))
    if t.get("mission") and not m:
        t["round"] = "next"
    if m:
        t.update(minutes=m.get("minutes"), form=m.get("form"), points=PT.get(m["id"]), zone=m.get("zone"), slot=m.get("slot"))
        if m.get("benefit"): t["benefit"] = m["benefit"]
        if m.get("round"): t["round"] = {"this": "current", "next": "next"}.get(m["round"], t.get("round"))
have = {t.get("mission") for t in CAT["tasks"]}
for m in ms:
    if m["id"] not in have:
        CAT["tasks"].insert(len([t for t in CAT["tasks"] if t.get("round") == "current"]), dict(id=m["id"], mission=m["id"], round={"this": "current", "next": "next"}.get(m.get("round"), "current"), category="basic", icon="✨", title=m["title"], desc=m.get("vj_intro", ""), benefit=m.get("benefit", ""), minutes=m.get("minutes"), form=m.get("form"), points=PT.get(m["id"]), zone=m.get("zone")))
CR = src.get("course_rules", {}) or {}
COURSEJ = json.dumps({"slots": CR.get("slots", {}), "onboarding": CR.get("onboarding", {}), "after_deadline": CR.get("after_deadline")}, ensure_ascii=False)
CATJ = json.dumps({k: CAT[k] for k in ["rounds", "categories", "tasks"]}, ensure_ascii=False)
NOT = json.dumps([n for n in src.get("notices", []) if isinstance(n, str)], ensure_ascii=False)
for bad in ("verify", "answers", "facilitator"):
    assert bad not in json.dumps(ms, ensure_ascii=False) + CATJ, bad

p = os.path.join(R, "office-world/participant/participant-mode.js")
s = open(p, encoding="utf-8").read()
def rep_line(s, name, val):
    lines = s.split("\n")
    idx = [i for i, l in enumerate(lines) if l.startswith("const " + name + " = ")]
    assert len(idx) == 1, name
    l = lines[idx[0]]
    # 값 끝(첫 ';' + 공백·주석)까지 바꾸고 뒤 주석은 보존
    head = "const " + name + " = "
    body = l[len(head):]
    dec = json.JSONDecoder()
    _, end = dec.raw_decode(body)
    lines[idx[0]] = head + val + body[end:]
    return "\n".join(lines)
for n, v in (("MISSIONS", json.dumps(ms, ensure_ascii=False)), ("TASKS", json.dumps(T, ensure_ascii=False)), ("CATALOG", CATJ), ("COURSE", COURSEJ), ("NOTICES", NOT)):
    s = rep_line(s, n, v)
open(p, "w", encoding="utf-8").write(s)

p = os.path.join(R, "office-world/participant/point-tasks.html")
s = open(p, encoding="utf-8").read()
lines = s.split("\n")
idx = [i for i, l in enumerate(lines) if l.startswith("const CAT=")]
assert len(idx) == 1
l = lines[idx[0]]; dec = json.JSONDecoder()
_, e1 = dec.raw_decode(l, len("const CAT="))
assert l[e1:].startswith(", COURSE=")
_, e2 = dec.raw_decode(l, e1 + len(", COURSE="))
lines[idx[0]] = "const CAT=" + CATJ + ", COURSE=" + COURSEJ + l[e2:]
open(p, "w", encoding="utf-8").write("\n".join(lines))
print("participant-mode.js·point-tasks.html ok", len(ms), "missions")
