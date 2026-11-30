# -*- coding: utf-8 -*-
"""참가자 페이지(participant/index.html) 생성기: POINT 태스크 목록 + 핸즈온 실습 + 내 포인트를 한 화면에.
읽는 파일(정본은 그대로): ../handson/missions.json(미션 정본), ../office-world/participant/tasks-catalog.json(카드 문구),
../points/points-1기.json(포인트), ../handson/build_page.py의 TOOL(도구별 메뉴 안내).
정답 파일(handson/facilitator/)과 채점 기준(verify)은 읽지도 넣지도 않는다.
실행: python3 participant/build.py   (저장소 루트에서)"""
import ast, html, json, os
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
J = lambda p: json.load(open(os.path.join(R, p), encoding="utf-8"))
doc, cat, pts = J("handson/missions.json"), J("office-world/participant/tasks-catalog.json"), J("points/points-1기.json")
src = open(os.path.join(R, "handson/build_page.py"), encoding="utf-8").read()
TOOL = next(ast.literal_eval(n.value) for n in ast.parse(src).body if isinstance(n, ast.Assign) and getattr(n.targets[0], "id", "") == "TOOL")

P = {t["id"]: t.get("points") for t in pts.get("tasks", [])}
M = {m["id"]: m for m in doc["missions"]}
pre = "../handson/"
# 미션 정본에는 있는데 카드가 없으면(예: 퀴즈 q1·q2) 미션 문구로 카드를 만든다(정본 우선)
carded = {t.get("mission") for t in cat["tasks"]}
auto = [{"id": m["id"], "mission": m["id"], "round": "current" if m.get("round", "this") == "this" else "next",
         "category": "basic" if m.get("basic") else "doc", "icon": "🧭" if m["id"].startswith("q") else "📌",
         "title": m["title"], "desc": m.get("vj_hint", ""), "benefit": m.get("benefit", ""), "ryan": m.get("vj_intro", "")}
        for m in doc["missions"] if m["id"] not in carded]
tasks = []
for t in auto + cat["tasks"]:
    x = {k: t.get(k) for k in ("id", "round", "category", "icon", "title", "desc", "benefit", "benefit_claude", "benefit_chatgpt", "ryan", "minutes", "form", "points")}
    x["ryan"] = t.get("dj") or t.get("ryan")  # 카드 대사: 구름다방 DJ 말투(tasks-catalog 0.4 dj), 예전 ryan도 읽음
    m = M.get(t.get("mission") or "")
    if m:
        x.update(slot=m.get("slot"), short=m.get("short"), minutes=m["minutes"], form=m["form"], points=P.get(m["id"], m.get("points")), zone=m["zone"], mtitle=m["title"],
                 skill=m["skill"], stars=m["stars"], vj_intro=m["vj_intro"], vj_hint=m["vj_hint"], steps=m["steps"],
                 prompt=m["prompt_template"], learn=m["learn"], artifact=m.get("artifact", ""),
                 submit=[{"key": q["key"], "question": q["question"]} for q in m["submit"]],
                 files=[pre + f for f in m.get("files", [])],
                 files_by_session={k: [pre + f for f in v] for k, v in (m.get("files_by_session") or {}).items()},
                 files_variant=[pre + f for f in m.get("files_variant", [])],
                 variant=m.get("variant"), form_url=m.get("form_url"), rule_questions=m.get("rule_questions"), principles=m.get("principles"),
                 tool_claude=TOOL.get(m["id"], ("", ""))[0], tool_chatgpt=TOOL.get(m["id"], ("", ""))[1])
        tut = os.path.join("handson", "tutorial", m["id"] + ".html")
        if os.path.exists(os.path.join(R, tut)):
            x["tutorial"] = pre + "tutorial/" + m["id"] + ".html"
    tasks.append(x)
# 포인트 정책 변경(양 님 11/30, 크루 웹앱 v0.9.15): 응모권·12/13시 추첨·최종 추첨 → 30P 럭키드로우. 정본(missions.json notices)이 고쳐지면 할 일 없음
OLD_NOTICE = "회차 당일 12:00와 13:00에 응모권 추첨(커피)이 있습니다. 포인트 10P마다 응모권 1장이 생깁니다. 최종 추첨은 12/15 회차가 끝난 뒤 한 번에 합니다."
NEW_NOTICE = "포인트 30P마다 크루 웹앱에서 럭키드로우를 직접 돌릴 수 있어요(1번에 30P 차감). 구름다방 커피 쿠폰, 카카오프렌즈샵 상품, Something new 중 하나가 나오거나 '다음 기회에!'예요. 12월 22일(화) 밤 11:59까지 돌릴 수 있어요."
notices = [NEW_NOTICE if n == OLD_NOTICE else n for n in doc.get("notices", [])]
data = {"rounds": cat["rounds"], "categories": cat["categories"], "notices": notices,
        "base_date": doc.get("base_date"), "rules": doc.get("course_rules", {}), "pointsPerTicket": pts.get("pointsPerTicket", 10), "tasks": tasks}
blob = json.dumps(data, ensure_ascii=False).replace("</", "<\\/")
for bad in ("verify", "answers", "facilitator"):
    assert bad not in blob, bad
tpl = open(os.path.join(R, "participant/template.html"), encoding="utf-8").read()
open(os.path.join(R, "participant/index.html"), "w", encoding="utf-8").write(tpl.replace("/*__DATA__*/null", blob))
print("participant/index.html ok", len(tasks), "tasks")
