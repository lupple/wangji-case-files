#!/usr/bin/env python3
"""Offline tests (no API calls): python3 test_game.py"""
import json, server

def check(name, cond):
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
check("baseline notes fact id", server.baseline_fact("What is your pulse on the second day?")["id"] == "pulse_day2")
check("leak question gives no note", server.baseline_fact("What is your diagnosis?") is None)
check("public case has fact count", server.public_case()["facts_total"] == len(server.FACT_IDS))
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
check("keyword baseline is fooled by negation (why Step 5 judges)", server.submit("Kidneys are fine. Purge him, no need for tonify and descend.", 0)["score"] >= 45)
check("hint deduction applied", server.submit("疫 內傷重 兩感 不可下 腎水虧 合補降二法", 2)["score"] == 95)
print("ALL PASS")
