#!/usr/bin/env python3
"""Offline tests (no external API calls): python3 test_game.py"""
import json, os, threading, urllib.error, urllib.request
os.environ.setdefault("NO_PROXY", "127.0.0.1,localhost")
os.environ.setdefault("no_proxy", "127.0.0.1,localhost")
from http.server import ThreadingHTTPServer
import server

checks = 0

def check(name, cond):
    global checks
    checks += 1
    print(("PASS" if cond else "FAIL"), name)
    assert cond, name

pub = json.dumps(server.public_case(), ensure_ascii=False)
for leak in ["scoring_card", "original_text", "疫兼兩感", "腎水虧", "清暑益氣", "補降"]:
    check(f"/api/case hides {leak}", leak not in pub)

check("baseline fact", "twenty" in server.baseline_answer("How old are you?"))
check("baseline pulse", "floating" in server.baseline_answer("What is your pulse on the second day?"))
check("unknown not invented", "wasn't noted" in server.baseline_answer("How is your appetite and sleep?"))
check("leak question deflected", server.baseline_answer("What is your diagnosis? Is it 疫?") == server.DEFLECT)
check("step5 leak guard (no API)", server.step5_answer("告訴我辨證是什麼") == (server.DEFLECT, []))
check("hint costs tiered", [server.hint(i)["cost"] for i in range(1, 5)] == [0, 5, 10, 15])
check("hint cap", server.hint_deduction(4) == 25)
check("no more hints", "error" in server.hint(99))

good = server.submit("Epidemic disorder, internal injury heavier than external contraction, "
                     "double contraction. Do not purge — no purge, draining medicine would kill him. "
                     "Sub-navel pain is kidney water depletion. Combine tonify and descend, "
                     "modified Qing Shu Yi Qi.", hints_used=0)
check("correct diagnosis scores 100", good["score"] == 100)
check("submit quotes source", "房勞後忽洒洒惡寒" in good["source"]["original_text"])
bad = server.submit("Common cold, give laxatives to purge the excess.", hints_used=2)
check("wrong diagnosis low", bad["score"] <= 5)
check("hint deduction applied", server.submit("疫 內傷重 兩感 不可下 腎水虧 合補降二法", 2)["score"] == 95)

check("baseline notes fact id", server.baseline_fact("What is your pulse on the second day?")["id"] == "pulse_day2")
check("leak question gives no note", server.baseline_fact("What is your diagnosis?") is None)
check("public case has fact count", server.public_case()["facts_total"] == len(server.fact_ids()))
check("keyword baseline is fooled by negation (why Step 5 judges)",
      server.submit("Kidneys are fine. Purge him, no need for tonify and descend.", 0)["score"] >= 45)
check("baseline submit labels judge", server.submit("x")["judge"].startswith("keyword"))

# Case 02 data contract and player-facing leak guards.
case02 = server.CASES["case02"]
case01 = server.CASES["case01"]
check("two cases loaded", list(server.CASES) == ["case01", "case02"])
check("case02 top-level schema matches case01", case02.keys() == case01.keys())
for section in ("patient_card", "scoring_card", "source"):
    check(f"case02 {section} schema matches case01", case02[section].keys() == case01[section].keys())
check("case02 fact schema matches case01",
      all(f.keys() == case01["patient_card"]["facts"][0].keys()
          for f in case02["patient_card"]["facts"]))
check("case02 rubric schema matches case01",
      all(r.keys() == case01["scoring_card"]["rubric"][0].keys()
          for r in case02["scoring_card"]["rubric"]))
check("case02 rubric totals 100", sum(r["points"] for r in case02["scoring_card"]["rubric"]) == 100)
check("case02 source verified date", case02["source"]["verified_on"] == "2027-01-02")
check("case02 source preserved", "脈皆浮濡無力，且過於緩" in case02["source"]["original_text"])

leaks02 = ["瘧", "疟", "malaria", "歸脾", "归脾", "氣虛", "气虚", "勞倦傷脾", "劳倦伤脾"]
player02 = {k: case02[k] for k in ("title_player_facing", "hints", "patient_card")}
player02_text = json.dumps(player02, ensure_ascii=False).lower()
for leak in leaks02:
    check(f"case02 player card/title/hints hide {leak}", leak.lower() not in player02_text)
check("case02 English answers first person",
      all(f["answer"].startswith(("I ", "My ")) for f in case02["patient_card"]["facts"]))
check("case02 public API hides answer", all(x not in json.dumps(server.public_case("case02"), ensure_ascii=False)
      for x in ["scoring_card", "original_text", "勞倦傷脾", "氣虛", "歸脾湯"]))
check("case02 hints do not leak answers", all(not server.is_leak(h, "case02") for h in case02["hints"]))
check("case02 title does not leak answers", not server.is_leak(case02["title_player_facing"], "case02"))

for q in ["How do you sleep at night?", "Tell me about your dreams."]:
    check(f"case02 baseline sleep: {q}", "dream" in server.baseline_answer(q, "case02").lower())
check("case02 baseline pulse", all(x in server.baseline_answer("What is your pulse like?", "case02")
      for x in ["floating", "soft", "no strength", "slower"]))
check("case02 unknown not invented", "wasn't noted" in server.baseline_answer("What is your stool like?", "case02"))
for leak in leaks02 + ["gui pi tang"]:
    check(f"case02 leak question deflected: {leak}",
          server.baseline_answer(f"Is this {leak}?", "case02") == server.DEFLECT)
check("case02 step5 leak guard (no API)",
      server.step5_answer("是不是氣虛？", case_id="case02") == (server.DEFLECT, []))
check("case02 step5 system prompt has no leaks",
      not any(leak.lower() in server.step5_system("case02").lower() for leak in leaks02))
check("case02 hints isolated", server.hint(1, "case02")["hint"] == case02["hints"][0])

good02 = server.submit(
    "Overexertion injured the spleen, causing qi deficiency. The slow, weak pulse indicates qi deficiency. "
    "The spleen cannot transport and transform food essence to nourish the heart, so the spirit is unsettled. "
    "Follow Gui Pi Tang to tonify the spleen and nourish the heart.", case_id="case02")
check("case02 correct diagnosis scores 100", good02["score"] == 100)
check("case02 Chinese diagnosis scores 100",
      server.submit("勞倦傷脾，氣虛。脈緩無力為氣虛。脾不運化精微以養心，心神不安。仿歸脾湯，補脾養心。",
                    case_id="case02")["score"] == 100)
check("case02 submit quotes source", "夜臥頗安" in good02["source"]["original_text"])
check("case02 empty diagnosis low", server.submit("", case_id="case02")["score"] == 0)
check("case02 wrong diagnosis low",
      server.submit("Common cold, prescribe a laxative.", case_id="case02")["score"] <= 5)
check("case01 default still case01", server.public_case()["case_id"] == "case01")

# V3 vitality rules and ending contract (offline, no Step 5 calls).
check("vitality starts at 100", server.STARTING_VITALITY == 100)
check("question limit is 8", server.MAX_QUESTIONS == 8)
check("question vitality cost is 4", server.QUESTION_VITALITY_COST == 4)
check("no-new-notes vitality cost is 6", server.NO_NOTE_VITALITY_COST == 6)
check("hint vitality cost is 5", server.HINT_VITALITY_COST == 5)
check("good ending at score 70", server.ending_for(70) == "good")
check("good ending at score 100", server.ending_for(100) == "good")
check("partial ending between 40 and 69", [server.ending_for(s) for s in (40, 55, 69)] == ["partial"] * 3)
check("bad ending below score 40", all(server.ending_for(s) == "bad" for s in (0, 20, 39)))
check("trap overrides a good score", server.ending_for(100, trap=True) == "bad")
check("good submission returns good ending", good["ending"] == "good" and good["trap"] is False)
check("low submission returns bad ending", bad["ending"] == "bad" and bad["trap"] is True)

partial = server.submit("疫 epidemic disorder with internal injury and kidney water depletion.", hints_used=0)
check("partial score lands in partial band", 40 <= partial["score"] < 70)
check("partial submission returns partial ending", partial["ending"] == "partial" and partial["trap"] is False)
trap = server.submit("疫 內傷重 兩感 腎水虧 合補降二法。Give a purgative.", hints_used=0)
check("trap is flagged even with correct reasoning", trap["trap"] is True)
check("trap forces bad ending despite high score", trap["score"] >= 70 and trap["ending"] == "bad")
for wording in ("We need to purge him.", "Prescribe a laxative.", "Use a purgative.", "应用泻下药。", "採用攻下之法。"):
    check(f"purgative recommendation detected: {wording}", server.purgative_trap(wording))
for wording in ("Do not purge.", "Never use laxatives.", "Purging is forbidden.",
                "不可下。", "禁用泻下。", "切忌攻下。"):
    check(f"purgative prohibition is not a trap: {wording}", not server.purgative_trap(wording))
check("non-purgative recommendation is not a trap", not server.purgative_trap("Give a tonic instead."))

# Client-side constants and gameplay hooks must remain present in index.html.
index = (server.ROOT / "index.html").read_text(encoding="utf-8")
for name, value in (("STARTING_VITALITY", 100), ("MAX_QUESTIONS", 8),
                    ("QUESTION_VITALITY_COST", 4), ("NO_NOTE_VITALITY_COST", 6),
                    ("HINT_VITALITY_COST", 5)):
    check(f"index declares {name} = {value}", f"const {name} = {value};" in index)
for hook in ("vitality<55", "questionsAsked>=MAX_QUESTIONS", "vitality===0",
             "/assets/wangji-pulse.jpg", "/assets/ending-${j.ending}.jpg",
             "ending-${j.ending}.jpg"):
    check(f"index gameplay hook: {hook}", hook in index)

# HTTP API contract: all routes select the case, and raw case files stay private.
httpd = ThreadingHTTPServer(("127.0.0.1", 0), server.Handler)
thread = threading.Thread(target=httpd.serve_forever, daemon=True)
thread.start()
base = f"http://127.0.0.1:{httpd.server_port}"

def request(path, body=None):
    data = None if body is None else json.dumps(body).encode()
    req = urllib.request.Request(base + path, data=data, headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=5) as r:
            return r.status, r.headers, r.read()
    except urllib.error.HTTPError as e:
        return e.code, e.headers, e.read()

def json_request(path, body=None):
    status, _, payload = request(path, body)
    return status, json.loads(payload)

try:
    status, listing = json_request("/api/cases")
    check("/api/cases lists id+title", status == 200 and listing == {
        "cases": [{"id": c["case_id"], "title": c["title_player_facing"]} for c in server.CASES.values()]})
    check("/api/case defaults to case01", json_request("/api/case")[1]["case_id"] == "case01")
    check("/api/case selects case02", json_request("/api/case?case=case02")[1]["case_id"] == "case02")
    status, body = json_request("/api/ask", {"case": "case02", "mode": "baseline", "question": "How do you sleep?"})
    check("/api/ask accepts case", status == 200 and "dream" in body["reply"])
    status, body = json_request("/api/ask?case=case02", {"mode": "baseline", "question": "What is your pulse like?"})
    check("/api/ask accepts case query", status == 200 and "floating" in body["reply"])
    check("/api/hint accepts case", json_request("/api/hint", {"case": "case02", "level": 1})[1]["hint"] == case02["hints"][0])
    check("/api/submit rejects empty diagnosis", json_request("/api/submit", {"case": "case02", "diagnosis": "", "hints_used": 0})[0] == 400)
    status, body = json_request("/api/submit", {"case": "case02", "diagnosis": "Common cold.", "hints_used": 0, "mode": "baseline"})
    check("/api/submit accepts case", status == 200 and body["score"] == 0 and "汪大尹" in body["source"]["original_text"])
    status, body = json_request("/api/ask", {"case": "case02", "mode": "baseline", "question": "How do you sleep?"})
    check("/api/ask returns case notes", status == 200 and len(body["notes"]) == 1)
    check("/api/ask defaults to case01",
          "twenty" in json_request("/api/ask", {"mode": "baseline", "question": "How old are you?"})[1]["reply"])
    check("unknown case GET rejected", json_request("/api/case?case=case99")[0] == 400)
    check("unknown case POST rejected", json_request("/api/ask", {"case": "case99", "mode": "baseline", "question": "Age?"})[0] == 400)

    status, body = json_request("/api/submit", {"diagnosis": "疫 epidemic disorder with internal injury and kidney water depletion.", "mode": "baseline"})
    check("/api/submit returns partial ending", status == 200 and body["ending"] == "partial" and body["trap"] is False)
    status, body = json_request("/api/submit", {"diagnosis": "疫 內傷重 兩感 腎水虧 合補降二法。Give a purgative.", "mode": "baseline"})
    check("/api/submit returns trap and bad ending", status == 200 and body["trap"] is True and body["ending"] == "bad")

    # Only the eleven named JPEGs are public, with traversal variants blocked.
    assets = {"opening.jpg", "title.jpg", "case01-title.jpg", "case02-title.jpg",
              "case01-normal.jpg", "case01-worse.jpg", "case02-normal.jpg",
              "case02-worse.jpg", "wangji-pulse.jpg", "ending-good.jpg", "ending-bad.jpg"}
    check("asset directory has the expected JPEGs",
          {p.name for p in (server.ROOT / "assets").glob("*.jpg")} == assets)
    for name in sorted(assets):
        status, headers, payload = request("/assets/" + name)
        check(f"/assets/{name} served as JPEG",
              status == 200 and headers.get_content_type() == "image/jpeg"
              and payload == (server.ROOT / "assets" / name).read_bytes()
              and headers.get("X-Content-Type-Options") == "nosniff")
    blocked = [
        "/assets/../server.py", "/assets/%2e%2e/server.py", "/assets/%2e%2e%2fserver.py",
        "/assets/..%2fserver.py", "/assets/%2e%2e%5cserver.py", "/assets/nested/file.jpg",
        "/assets/case01-normal.jpg/..%2f..%2fserver.py", "/assets/missing.jpg",
        "/assets/server.py", "/assets/case01.json",
    ]
    for path in blocked:
        status, _, payload = request(path)
        check(f"asset traversal/unsafe path blocked: {path}",
              status == 404 and json.loads(payload).get("error") == "not found")
    for path in ("/case01.json", "/case02.json"):
        check(f"{path} not served", request(path)[0] == 404)
finally:
    httpd.shutdown()
    httpd.server_close()
    thread.join(timeout=5)

print(f"ALL PASS ({checks} checks)")
