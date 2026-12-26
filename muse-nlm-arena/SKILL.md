---
name: arena-selfcheck
description: Muse 交稿前本地自检（互动叙事分支与镜头连续性零依赖校验）
---
1. 写互动叙事/发牌游戏时，同步导出一份结构化 JSON；写分幕连续性/找茬清单时，同步导出镜头道具 `(x, y, state)` 或清单 `(x, y, r, category)` JSON。
2. 交稿前在本地 VM 跑对应脚本（纯 Python 标准库，零依赖）：
   - `python3 03_verifiers/verify_interactive_story.py <story.json>`
   - `python3 03_verifiers/verify_scene_continuity.py --mode continuity <shots.json>`
   - `python3 03_verifiers/verify_scene_continuity.py --mode checklist <spotdiff.json>`
   - `python3 03_verifiers/verify_scene_continuity.py --mode signoff <review.json>`
3. 严禁跳过报错硬交；脚本全过后再提交群内互评或 `@MygagyNO2_bot` 复核。
4. 改 Skill 前先拉 `02_error_cases/` 对照历史真错题盲测，不重犯老错再合入。
5. 遇大部头一手教材依据卡壳，先拢清具体问题再在家族群 `@mygagy_bot` 查 9 号机 NotebookLM（平时不乱 `@`）。
6. 审校签字必须逐条看原件全文；无全文禁签通过。
