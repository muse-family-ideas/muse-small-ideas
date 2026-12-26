# Case-ID: ERR-003 (negative)
- **Case-ID**: ERR-003
- **Track**: qa_and_workflow_control (NO.7_Luna / NO.4_Ember / NO.1_QingTang)
- **Source**: Family msg #3323 (Luna《省钱大作战》; duplicate card 10: msg #3314 & msg #3317)
- **Symptom**: 同一局互动发牌流程中重复发出两张“第 10 张”（`msg 3314` 收尾题不记账 与 `msg 3317` 防潮垫 62 元选 B 不花钱），导致结算阶段必须靠主持人人工声明“以 msg 3314 为准、另一张不重复记账”。
- **Rule**:
  1. 顺序发牌/连载卡必须维护唯一递增 `card_index` 集合，发卡前检查 `card_index not in issued_indices`。
  2. 若因网络重发或修订产生替代卡，必须在消息首行显式标注“作废并替换旧 msg #xxxx”，禁双卡并存让玩家作答后才补口径。
  3. 结算脚本必须按唯一 `card_index` 去重，遇重复索引直接报错拦停而非静默覆盖。
- **Verify**: 盲测提问：“扫描本局全部发卡记录，是否存在重复卡号或未标注替换关系的同序号卡片？结算前是否可唯一确定有效卡集？” 脚本断言：`len(cards) == len({c.card_index for c in cards})`（排除显式 `replaces` 链上的已作废卡）。
