在当前目录（Case Files of Wang Ji 游戏，server.py/index.html/case01.json/test_game.py）加第2案，并改成多案可选。要求：

1. 新建 case02.json，结构与 case01.json 完全一致（case_id/title_player_facing/hints/patient_card{persona,opening_line,facts[{id,fact,answer,topic}],unknown_policy,note}/scoring_card{diagnosis,diagnosis_en,key_reasoning[{point,en}],treatment,treatment_en,outcome,outcome_en,rubric[{id,criterion,keywords,points}]}/source{book,author,base_edition,url,location_in_source,original_text,transcription_note,verified_on}）。
原文（已核对 https://jicheng.tw/tcm/book/石山醫案/index.html 卷之上，2027-01-02，异体字保留）：
「邑人汪大尹，年幾七十。形色蒼白，勞倦病瘧。瘧止，胸膈痞悶，心惡痰多，不思飲食，懶倦，口苦頭痛，夜夢紛紜，兩腿時癢。予為診之，脈皆浮濡無力，且過於緩。醫書云，脈緩無力者，氣虛也。又云，勞則氣耗。又云，勞倦傷脾。脾傷不能運化精微以養心，故心神為之不安，宜仿歸脾湯例治之。人參二錢，麥門冬、白朮各一錢，歸身、酸棗仁、茯神各八分，黃芩、陳皮各六分，枳實、甘草各五分，川芎七分，煎服二帖，夜臥頗安。但藥後覺嘈，食則吞酸口淡。減去枳實，加山楂七分、吳茱萸二分服之，仍用參、朮、歸、芎、山梔、山楂，丸服而愈。」
病人卡：只给可问事实（年近七十、形色苍白、劳倦后发病、发作已止、胸膈痞闷、恶心痰多、不思饮食、懒倦、口苦头痛、夜梦纷纭、两腿时痒、脉浮濡无力且过缓），英文 answer 第一人称。绝对不能出现病类名「瘧/疟/malaria」及诊断（气虚/劳倦伤脾/归脾汤）在 patient_card、title、hints 里；hints 只引导提问方向不泄答案。title 英文如 Case 02 — The Elderly Official Who Could Not Sleep（不泄病名）。
评分卡 rubric 总分100：劳倦伤脾/气虚、脉缓无力主气虚、脾不运化精微养心致心神不安、仿归脾汤（补脾养心）治法，各25左右，keywords 中英都有。

2. server.py 改多案：加载 case01.json+case02.json，/api/case?case=case02、/api/ask、/api/hint、/api/submit 都接受 case 参数（默认 case01 兼容旧调用），/api/cases 返回案列表（id+title）。泄漏词表按案：case02 泄漏词含 瘧|疟|malaria|歸脾|归脾|氣虛|气虚|勞倦傷脾。case 文件本身仍不对外服务。保持 stdlib only。
3. index.html 加案件选择下拉，切换时重置对话/提示/分数，其余功能不变。
4. test_game.py 扩充：case02 病人卡无泄漏词、baseline 问睡眠/脉象能答、未知不编、满分诊断得分高、空诊断低分。离线可跑。
5. STEPCODE_LOG.md 追加一条：2027-01-02 Step Code CLI（API路线，provider stepapi/model step-5）加第2案并改多案，测试结果（你实际跑 test_game.py 后如实写）。
6. README.md 更新状态：两案可选。
跑 python3 test_game.py 全部通过再结束。不要打印任何 key/token。
