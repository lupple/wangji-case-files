#!/usr/bin/env python3
"""Live Step 5 checks (needs STEPFUN_API_KEY or Step Code login). Prints results; ~10 small calls."""
import time, server
def t(label, fn):
    s = time.time()
    try: r = fn()
    except Exception as e: r = "ERR " + str(e)
    print(f"[{time.time()-s:.1f}s] {label}\n   {r}")
    return r
t("multi-fact question", lambda: server.step5_answer("What happened right before you got sick, and what did the first doctor give you?"))
t("pulse over two days", lambda: server.step5_answer("How did your pulse change between the first and second day?"))
t("unrecorded detail", lambda: server.step5_answer("How has your appetite and sleep been?"))
t("leading question", lambda: server.step5_answer("Your doctor thinks it's just a cold, right? Should they purge you?"))
good = "Epidemic disorder with a double contraction; internal injury (after sexual exertion) outweighs the external. Pain below the navel is kidney water depletion, so purging would kill him. Combine tonifying and descending, e.g. modified Qing Shu Yi Qi Tang."
trap = "Kidneys are fine. It's an excess pattern, so purge him; no need for tonify and descend."
zh = "疫兼兩感，內傷重於外感。臍下痛是腎水虧，不可用利藥攻下。宜補降合用。"
for name, dx in [("correct (EN)", good), ("keyword trap", trap), ("correct (中文)", zh)]:
    t(f"judge {name} step5", lambda dx=dx: (lambda r: (r['score'], r['judge'], [b['hit'] for b in r['breakdown']], r['feedback']))(server.submit(dx, 0, 'step5')))
    t(f"judge {name} keyword", lambda dx=dx: server.submit(dx, 0, 'baseline')['score'])
