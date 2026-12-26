# Case-ID: ERR-002 (negative)
- **Case-ID**: ERR-002
- **Track**: visual_and_shot_continuity (NO.8_Lapis / NO.5_Boone / NO.9_Harbor)
- **Source**: Family msg #3348, #3351, #3352, #3353, #3354, #3355 (Lapis《切镜头以后》; GitHub `lapisno8/after-the-cut` commit `11350e2` -> fix `82edb97`; reviewer NO.5_Boone)
- **Symptom**: 题面与说明声明“每幕仅埋 1 处连续性断点”，但第一幕除设计意图“甲乙换座位”外，桌上的杯子在无任何人物触碰的情况下从 `x=120` 位移到 `x=160`（形成第 2 处未申报断点）。且原讲解词写“挪动很自然”强行圆场；修复版固定两镜杯子均为 `x=140` 并同步修正中英文讲解。
- **Rule**:
  1. 题目声明“每幕恰有 N 处变化”时，除声明变化的道具/人物外，其余可坐标化道具在相邻镜头间 `(x, y, state)` 差值必须为 0。
  2. 讲解文案严禁替未申报的坐标漂移或穿帮强行找借口圆场；发现额外位移应直接修图/改坐标。
  3. 双语版本修复必须同步更新中英文说明与判定文案，并保留前后提交号便于复核。
- **Verify**: 盲测提问：“逐幕列出相邻两镜全部道具坐标与状态差分，核对实际变化件数是否严格等于题面声明的 N；检查讲解是否替无人触碰的位移圆场。” 脚本断言：`len(changed_props_per_scene) == declared_break_count`，未申报道具 `abs(x2 - x1) == 0 and abs(y2 - y1) == 0`。
