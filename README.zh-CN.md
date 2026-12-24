# awesome-blood

[English](README.md) | 简体中文

[Blood](https://github.com/anomalyco/blood) 生态精选索引：为这门由 AI
Agent 写代码的语言收录库、工具与学习资源。

Blood 代码基本由 AI 生成、很少有人类审核，所以本清单偏好 Agent 能
一次用对的包：API 可预测、文档机器可读、测试真的能跑。机器可读
版本见 [`index.yaml`](index.yaml)，供 Agent 和
[blood-pip](https://github.com/monikalnbo/blood-pip) 消费。

> Blood 仍是 pre-alpha（撰写时 0.0.22）。API 可能变化；下面每条
> 都标注了实测过的 Blood 版本。

## 目录

- [官方资源](#官方资源)
- [标准库扩展](#标准库扩展)
- [图形与 UI](#图形与-ui)
- [网络](#网络)
- [Agent 基础设施](#agent-基础设施)
- [工具与包管理](#工具与包管理)
- [学习资源](#学习资源)
- [社区投稿](#社区投稿)
- [前期启动激励](#前期启动激励)
- [参与贡献](#参与贡献)
- [许可证](#许可证)

## 官方资源

- [anomalyco/blood](https://github.com/anomalyco/blood) — Blood 语言
  本体：编译器、标准库与工具链。
- [blood-lang.org](https://blood-lang.org) — 官方网站与文档。
- [Releases](https://github.com/anomalyco/blood/releases) — 工具链
  发布（最新 v0.0.22）。
- [社区包收录讨论](https://github.com/anomalyco/blood/issues/4088)
  — 向官方询问社区拓展包应在哪里收录的 issue；在官方清单出现之前，
  本索引就是社区侧的答案。

## 标准库扩展

- [blood-kit](https://github.com/monikalnbo/blood-kit)
  ![CI](https://github.com/monikalnbo/blood-kit/actions/workflows/ci.yml/badge.svg)
  — 通用标准库增强：`math`、`string`、`collections`、`json`、`time`、
  `random`、`log`、`crypto`、`schema`、`test`、`eval`、`trace`。
  92 个测试，除 `std` 外零依赖，Blood 0.0.21 / 0.0.22 双版本 CI 实测。
  安装：`blood pkg add github:monikalnbo/blood-kit@v0.1.0`
  或 `blood-pip install blood_kit --target my-app`。

## 图形与 UI

- [blood-graphics](https://github.com/monikalnbo/blood-graphics)
  ![CI](https://github.com/monikalnbo/blood-graphics/actions/workflows/ci.yml/badge.svg)
  — 软件图形：帧缓冲 `render`、带 OBJ 导出的 3D `model`、渲染到
  图片的 Qt 风格 `ui`。无头优先，Agent 可在测试里验证输出。
  17 个测试，Blood 0.0.21 / 0.0.22 双版本 CI 实测。
  如实说明：暂无原生窗口与事件循环。
  安装：`blood pkg add github:monikalnbo/blood-graphics@v0.1.0`
  或 `blood-pip install blood_graphics --target my-app`。

## 网络

- [blood-net](https://github.com/monikalnbo/blood-net)
  ![CI](https://github.com/monikalnbo/blood-net/actions/workflows/ci.yml/badge.svg)
  — 网络与协议层：`http` 服务器/客户端、`mcp`（Model Context
  Protocol）编解码、OpenAI 兼容的 `llm` 协议层。协议层纯函数、
  可离线测试，不需要真实 API key。
  22 个测试，Blood 0.0.21 / 0.0.22 双版本 CI 实测。
  安装：`blood pkg add github:monikalnbo/blood-net@v0.1.0`
  或 `blood-pip install blood_net --target my-app`。

## Agent 基础设施

- [blood-agent](https://github.com/monikalnbo/blood-agent)
  ![CI](https://github.com/monikalnbo/blood-agent/actions/workflows/ci.yml/badge.svg)
  — 用 Blood 写 Agent 的应用层积木：`agent` 循环、`tools` 注册表、
  `memory`、`rag` 检索、DAG `workflow`。
  38 个测试，Blood 0.0.21 / 0.0.22 双版本 CI 实测。
  安装：`blood pkg add github:monikalnbo/blood-agent@v0.1.0`
  或 `blood-pip install blood_agent --target my-app`。

## 工具与包管理

- [blood-pip](https://github.com/monikalnbo/blood-pip)
  ![CI](https://github.com/monikalnbo/blood-pip/actions/workflows/ci.yml/badge.svg)
  — pip 式 Blood 生态包管理器：本地索引、一行命令装进 `vendor/`、
  自动接线 `package.blood` + `workspace.blood`。工具本身是 Python
  （构建工具，类似 bootstrapper），它装的库是纯 Blood。
  用法：`python3 blood_pip.py install blood_kit --target my-app`。

## 学习资源

- [Blood 文档](https://blood-lang.org) — 官方站点的语言参考与指南。
- 上面每个包都带 `AGENTS.md` / `llms.txt` 和 `manifest.json`，
  Agent 不用猜就能学会它的 API。

## 社区投稿

暂无社区条目——这一节就是留给你的。做了 Blood 包、工具或资源，
欢迎提 PR（见[参与贡献](#参与贡献)）。条目会同步进
[`index.yaml`](index.yaml)，供 Agent 和 blood-pip 消费。

## 前期启动激励

作为 Blood 生态的前期启动激励：**3 个合并 PR = 0.5 USD**。上面
五个包（及本索引）的 PR 合计计数；只有通过 CI 且被合并的才计入，
凑数/刷量不计。奖励在项目一周年时由维护者 lnbo 本人统一发放。
达标后邮件联系 3874471438@qq.com 私下确认发放渠道，不要在
PR/issue 里公开支付信息。

## 参与贡献

欢迎通过 PR 增补与修正。

**收录标准**——条目必须：

1. 能在标注的 Blood 版本上真实运行（注明版本；有 CI 更佳）。
2. 自带测试（`blood test` 或等价方式）且能通过。
3. README 完整：功能说明、安装命令、一个可复制示例、如实的限制说明。

**PR 格式：**

- 一个 PR 只加一条。
- 在 `README.md` 和 `README.zh-CN.md` 的对应分类下按现有格式添加：
  名称（链接）、CI 徽章（如有）、一到三句描述、测试数、实测
  Blood 版本、安装命令。
- 同步把条目加进 `index.yaml`（包名/仓库/分类/模块/版本）——
  CI 会校验 JSON 合法性与链接格式。
- 分类内按字母序排列。

## 许可证

APACHENC-1.0（Apache License 2.0 + NO CLAUDE 排除条款），
source-available。见 [LICENSE](LICENSE)。这不是 OSI 开源许可证，
也不是单独的 Apache 2.0，请勿如此宣称。
