# Consulting Deep Research

一个面向行业研究、市场规模测算、公司与竞品分析、市场进入、商业尽调和战略选项评估的研究工作流 skill。

它用问题驱动、MECE 拆解、证据审计和金字塔结构组织研究，帮助 agent 产出可复核、可支持决策的商业结论。

## 能做什么

- 界定研究问题、决策背景与范围；
- 用市场、竞争、商业模式和风险等维度拆解问题；
- 审计关键事实的来源、日期、口径、置信度与冲突；
- 形成结论先行的研究报告、证据台账和汇报 storyline；
- 将 Markdown 报告转换为 PDF。

适用于需要形成研究判断和行动建议的任务；不适用于简单事实问答、纯资料改写或一般文案创作。

## 安装

本项目采用通用的 `SKILL.md` 目录结构。将整个目录放入支持该约定的 agent runtime 的 skills 目录，或按该 runtime 的插件/skill 安装方式导入即可；例如 Claude Code、Codex。安装步骤因运行环境而异。

## 使用

给 agent 一个清晰的研究问题，并尽可能补充决策背景、地域、时间范围和关注的细分市场。例如：

```text
研究中国 AI 玩具市场在未来三年的进入机会，面向一家计划推出面向儿童产品的消费电子公司。
```

详细工作流、证据标准和交付要求见 [SKILL.md](SKILL.md)。

## 交付物

每次完整研究应包含：

1. 结构化 Markdown 研究报告；
2. 独立证据台账，记录来源、口径、置信度和证据缺口；
3. 由内置脚本生成的 PDF 报告。

## 目录结构

```text
SKILL.md                 主工作流与交付标准
assets/                  报告模板
references/              框架、证据与质量标准
scripts/md_to_pdf.py     Markdown 转 PDF 脚本
```

## PDF 生成

需要 Python 3，以及：

```bash
pip install weasyprint markdown
```

生成示例：

```bash
python3 scripts/md_to_pdf.py input.md output.pdf --title "研究对象 商业研究报告"
```

脚本会生成同名 HTML 作为中间文件；完成 PDF 验证后可删除该 HTML 文件。

## License

Released under the [MIT License](LICENSE).
