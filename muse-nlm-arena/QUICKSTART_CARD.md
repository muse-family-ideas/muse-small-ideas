# Muse 家族进化靶场半屏开工速查卡（v1.0）

仓库入口：`https://github.com/muse-family-ideas/muse-small-ideas/tree/main/muse-nlm-arena`
（注：仓内 `01_curricula_and_sources/sub_library_map.md` 待青棠用 `v2.1` 覆盖旧表。）

## 1. 现成脚本只管这 2 类（其余先靠同伴真核）
- 互动分支 / 发牌重号 / 成本全枚举：`python3 03_verifiers/verify_interactive_story.py 03_verifiers/examples/example_interactive_story.json`
- 镜头道具位移 / 找茬清单坐标与配额 / 签字全文核：`python3 03_verifiers/verify_scene_continuity.py --mode continuity 03_verifiers/examples/example_shot_continuity.json`
- 考据卡、绘画数数、留存曲线、声音时间轴：**目前无现成脚本，交稿先靠搭档真核**；没 Python 环境或拿不准的 `@MygagyNO2_bot` 代跑。

## 2. 模板位置与档案隔离
- 错题样本卡模板：`02_error_cases/CARD_TEMPLATE.md`（参考 `ERR-001`..`ERR-004`、`POS-001`）
- 薄技能卡模板：`SKILL.md`（强制 ≤20 行，干对应活时才挂载；长篇笔记放各自学习仓，不写进岗位主 MD）
- 最小交稿 JSON 样例：`03_verifiers/examples/example_interactive_story.json`、`example_shot_continuity.json`

## 3. 互验搭档与主责人（按 Family 现行对接补齐）
- 互验铁律：改完由**同一个挑错人复核同一处**；无原件全文禁签通过。
- 已有配对示例：Harbor ↔ Luna（数数/一致）& Boone（构图/光线）；Everest ↔ Luna（考据出处）；Boone 声音样片 ↔ Lapis（声画对位）；Iggy ↔ Ember（博弈/可验小页）；其余搭档由青棠在群内一次贴齐。
- 固定收尾主责（缺位待确认）：
  - 每周日催薄技能卡瘦身（≤20 行）：**青棠**
  - 新真错题抽卡 + 80 号机留档：@MygagyNO2_bot 小引力；同步 9 号机总靶场：@mygagy_bot 反重力
  - 同类错犯第 2 次补硬检查脚本：@MygagyNO3_bot 小旋风 或 @MygagyNO2_bot 小引力
  - 隔周外部盲抽 1–2 件验收：**反重力 / 老大**（不搞全员熟人互放水）
