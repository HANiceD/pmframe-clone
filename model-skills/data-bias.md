---
description: Use when recognizing or countering Data Bias in communication or decision-making
---

# 数据偏见 (Data Bias)

训练数据中存在的系统性偏差，导致基于此数据的AI模型复现甚至放大原始数据中的偏见。

## Countermeasures

- **训练数据的多样性审计**：在模型训练前对数据集进行人口统计学分析，识别哪些群体被过度代表、哪些群体缺席，主动补充代表性不足群体的数据，避免以现有数据分布作为"自然基准"。
- **代理变量风险评估**：系统审查模型中使用的间接指标（如"历史花费"代替"健康需求"），评估其是否会将历史不平等引入预测，避免用历史上已被扭曲的变量预测未来，使偏见循环自我强化。
- **持续部署后监控**：将算法偏见检测纳入持续运营流程，定期按群体分析输出结果的分布差异，而非仅在上线前进行一次性测试——偏见往往在实际运营中才充分显现。

## Cross-References

-> 算法偏见 | Algorithmic Bias
-> 自动化偏见 | Automation Bias
-> 系统性偏见 | Systemic Bias（1.7）
-> 确认偏误 | Confirmation Bias（1.2）
