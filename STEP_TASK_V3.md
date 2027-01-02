# Step Code task: gamify Case Files of Wang Ji (v3)

Base: main e87c4cb. Assets already in assets/: opening.jpg title.jpg case01-title.jpg case02-title.jpg case01-normal.jpg case01-worse.jpg case02-normal.jpg case02-worse.jpg wangji-pulse.jpg ending-good.jpg ending-bad.jpg (AI-generated Ming gongbi style, no text/watermark).

Implement in index.html + server.py + test_game.py + README.md + STEPCODE_LOG.md:
1. Gameplay: patient vitality bar (100), max 8 questions. Each question -4 vitality (delay), question uncovering no new notes -6 extra (wrong/irrelevant), hint -5. At 0 or questions exhausted, must submit. Submit: score>=70 good ending (ending-good.jpg, vitality restored), score<40 or purgative trap diagnosis (contains purge/purgative/laxative/泻下/攻下 as recommendation) bad ending (ending-bad.jpg, vitality drops to near 0), else partial ending. Server /api/submit returns ending field good/bad/partial and trap boolean. Keep existing scoring/baseline/notes behavior.
2. Art: ancient paper / Ming medical book texture via CSS gradients, dialogue-box style log, CG banner image per case (case01-title/case02-title), patient portrait switches normal->worse when vitality<55, opening CG shown at start with Start button overlay, wangji-pulse shown on submit, ending CG in result. Serve /assets/*.jpg safely from server.py (path traversal guard).
3. Audio: WebAudio generated low guqin-like plucks ambient loop + success chime + worsening low tone, mute toggle button, starts only after user click. No external files.
4. Tests: extend test_game.py offline: assets served, traversal blocked, ending logic good/bad/trap/partial, vitality/question limit constants present in index. All tests pass.
5. README: assets source note (AI-generated for this project, Ming gongbi style), gameplay rules. STEPCODE_LOG: append honest entry dated 2027-01-02, Step Code CLI API route step-5.
Do not expose any key/email/UID. Run python3 test_game.py and fix until ALL PASS.
