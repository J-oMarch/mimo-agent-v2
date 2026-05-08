# MIMO API 免费 Token 申请 — 项目说明

## 项目名称

**MIMO Code Reviewer** — 多 Agent 自动代码审查系统

## 项目简介

本项目是一个基于多 Agent 协作的 Python 代码审查系统，能够自动扫描、分析、审查代码并生成结构化的质量报告。系统由四个 Agent 协同工作：

1. **ScannerAgent** — 基于 Python AST 解析代码结构，提取函数、类、导入等元数据
2. **AnalyzerAgent** — 规则引擎，检测代码问题（裸 except、可变默认参数、函数过长等）
3. **ReviewerAgent** — 通过 MIMO API 进行 AI 增强审查，从安全性、可读性、性能、风格四个维度给出建议
4. **ReporterAgent** — 汇总所有结果，生成 Markdown 报告和 JSON 评分

## 与 MIMO API 的结合

系统支持**双模式运行**：
- **本地模式**（无需 API key）：仅使用 ScannerAgent 和 AnalyzerAgent 进行基于规则的静态分析
- **AI 增强模式**（配置 MIMO_API_KEY）：在本地分析基础上，调用 MIMO API 进行智能代码审查，发现规则引擎难以检测的深层问题

LLM 客户端兼容 OpenAI chat completions 格式，零外部依赖，仅使用 Python 标准库。

## 技术亮点

- **零依赖**：纯 Python 标准库实现，无需安装任何第三方包
- **真实 AST 分析**：使用 Python ast 模块进行真实的代码结构解析，而非简单的文本匹配
- **多维度检测**：覆盖代码复杂度、函数设计、异常处理、安全性等多个维度
- **AI 可选**：MIMO API 作为增强层，无 key 时系统仍可完整运行
- **结构化输出**：同时生成人类可读的 Markdown 报告和机器可读的 JSON 数据

## 使用方式

```bash
pip install -e .

# 本地模式
code-reviewer --path ./your_project --output ./review_output

# AI 增强模式
MIMO_API_KEY=your_key code-reviewer --path ./your_project --output ./review_output
```
