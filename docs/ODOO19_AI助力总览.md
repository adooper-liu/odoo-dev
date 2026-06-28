# Odoo 19 AI 助力总览

> **AI = 导航员 + 整块生成器 + 规范审查员 + 排错助手**  
> **权威路径：** `/opt/odoo-dev/docs/ODOO19_AI助力总览.md`  
> 在 Cursor 聊天框输入 `@ODOO19_AI助力总览.md` 可引用全文。

**配套文档：**

- [ODOO19_小白最佳实践.md](./ODOO19_小白最佳实践.md) — 四要素口诀与日常节奏
- [ODOO19_开发工作流.md](./ODOO19_开发工作流.md) — 8 条工作流 + 决策图
- [ODOO19_odoo-gen命令指南.md](./ODOO19_odoo-gen命令指南.md) — `@odoo-gen:*` 可复制模板
- [ODOO19_小白开发指南.md](./ODOO19_小白开发指南.md) — Snippets、环境、防错

---

## 目录

1. [四层能力总览](#1-四层能力总览)
2. [L1 导航与规划](#2-l1-导航与规划)
3. [L2 整块代码生成](#3-l2-整块代码生成)
4. [L3 规范审查](#4-l3-规范审查)
5. [L4 排错与修复](#5-l4-排错与修复)
6. [上下文理解（@ 引用）](#6-上下文理解-引用)
7. [编辑器 AI 补全（灰色幽灵字）](#7-编辑器-ai-补全灰色幽灵字)
8. [AI 不适合替代的事](#8-ai-不适合替代的事)
9. [按开发阶段怎么用 AI](#9-按开发阶段怎么用-ai)
10. [与 Snippets 的分工](#10-与-snippets-的分工)
11. [快速话术索引](#11-快速话术索引)

---

## 1. 四层能力总览

```mermaid
flowchart TD
    A[你想做什么] --> B{碎片代码?}
    B -->|是| C[编辑器 Snippets<br/>非 AI，但配套]
    B -->|否| D{整块/复杂?}
    D -->|是| E[L2 Agent @odoo-gen:*]
    D -->|不确定| F[L1 导航 + L3 审查]
    E --> G[终端 -u 验证]
    F --> G
    C --> G
    G --> H{报错了?}
    H -->|是| I[L4 排错]
    H -->|否| J[完成 / 下一项]
```

| 层级 | AI 形态 | 小白最该用它做什么 |
|------|---------|-------------------|
| **L1 导航** | Agent + 工作流文档 | 不知道下一步写什么 |
| **L2 生成** | Agent `@odoo-gen:*` | 整块模块、安全、测试 |
| **L3 审查** | Agent + Skill 校验清单 | 改完怕不符合 Odoo 19 |
| **L4 排错** | Agent + 报错日志 | `-u` 失败、界面不显示 |

---

## 2. L1 导航与规划

AI 不只会写代码，更擅长 **帮你选路**。

| 你能问什么 | AI 会做什么 |
|-----------|------------|
| 「我想给任务加逾期提醒」 | 告诉你走工作流 3 还是 4，分几步 |
| 「demo 模块还缺什么」 | 对照官方教程列清单 |
| 「该用 Snippet 还是 @odoo-gen」 | 避免用大炮打蚊子 |

### 用法

在 Agent 聊天框 `@ODOO19_开发工作流.md`，或直接发：

```text
我想在 demo 模块实现：<一句话描述需求>。
请按工作流告诉我分几步、每步用什么工具。
```

详见 [ODOO19_开发工作流.md § 卡住时问 Agent 的万能句式](./ODOO19_开发工作流.md#卡住时问-agent-的万能句式)。

---

## 3. L2 整块代码生成

适合 **不会写、不想拼、要一次齐全** 的场景。在 **Agent 聊天框**以纯文字发送（不是 Snippets，不是代码文件里写）。

| 命令 | AI 能生成什么 |
|------|--------------|
| `@odoo-gen:module` | 完整模块：`manifest`、models、views、security、tests |
| `@odoo-gen:model` | 单个模型 + `models/__init__.py` 更新 |
| `@odoo-gen:views` | list / form / kanban / search + menu / action |
| `@odoo-gen:security` | Odoo 19 的 privilege + groups + ACL + ir.rule |
| `@odoo-gen:test` | `tests/` 单元测试骨架 |
| `@odoo-gen:inherit-model` | Python `_inherit` 扩展 |
| `@odoo-gen:inherit-view` | xpath 视图继承 |
| `@odoo-gen:wizard` | TransientModel + 向导视图 |
| `@odoo-gen:report` | QWeb PDF 报表 |
| `@odoo-gen:fix-odoo19` | 批量把 `<tree>`、`attrs` 等旧语法改成 Odoo 19 |

> 完整模板与参数说明 → [ODOO19_odoo-gen命令指南.md](./ODOO19_odoo-gen命令指南.md)

### 示例：给 demo 补安全

```text
@odoo-gen:security demo task

规则：Agent 只能看 user_id = 自己的 task
```

### 示例：生成完整模块

```text
@odoo-gen:module

模块名：my_module
输出目录：/opt/odoo-dev/odoo19_custom_addons
模型：
- task（name, description, state, user_id, date_deadline）
```

---

## 4. L3 规范审查

AI 能按 **Odoo 19 专用清单** 逐项检查，而不是泛泛说「看起来不错」。

输出格式通常为：

- ✅ 通过项
- ❌ 违规项（精确到文件路径）
- 🔧 修复建议（含正确写法对照）

### 审查整个模块

```text
加载 odoo19-dev-guide skill，审查 /opt/odoo-dev/odoo19_custom_addons/demo 是否符合 Odoo 19 规范。

按 SKILL.md 校验清单逐项输出：
- ✅ 通过项
- ❌ 违规项（文件路径 + 说明）
- 🔧 修复建议
```

### 审查单个文件

```text
审查 odoo19_custom_addons/demo/models/demo_task.py 是否符合 Odoo 19 规范。
```

**适合时机：** 大改之后、提交之前、从旧教程抄代码之后。

> 没有独立的 `@odoo-gen:review` 命令，用上述话术即可。

---

## 5. L4 排错与修复

| 场景 | AI 能做什么 |
|------|------------|
| `-u demo` 报错 | 读 traceback，定位 manifest / XML / ACL 问题 |
| 菜单不出现 | 查 action 顺序、权限、manifest `data` 列表 |
| 字段不显示 | 查视图是否 `<field>`、是否升级模块 |
| 抄了 Odoo 16 教程 | `@odoo-gen:fix-odoo19` 批量扫描修复 |

### 用法

把 **完整终端报错** 贴给 Agent，比只说一句「报错了」有效得多。

```text
升级 demo 模块报错，请帮我定位并修复：

<粘贴完整 traceback>
```

或：

```text
@odoo-gen:fix-odoo19

扫描目录：/opt/odoo-dev/odoo19_custom_addons/demo
```

详见 [开发工作流 · 工作流 7：排错](./ODOO19_开发工作流.md)。

---

## 6. 上下文理解（@ 引用）

AI 能 **读你项目里的真实代码**，而不是瞎编通用模板。

| 引用方式 | 用途 |
|---------|------|
| `@demo_task.py` | 基于现有模型加字段、改逻辑 |
| `@ODOO19_小白开发指南.md` | 按仓库规范回答 |
| `@ODOO19_开发工作流.md` | 按工作流引导分步 |
| `@odoo19.code-snippets` | 知道有哪些 Snippet 可用 |

**注意：** 聊天框 `@odoo-` 弹出的是 **项目文件列表**，不是 Snippet 触发，也不是 `@odoo-gen` 命令。

---

## 7. 编辑器 AI 补全（灰色幽灵字）

| 能力 | 评价 |
|------|------|
| 续写一两行 Python/XML | 偶尔有用 |
| Odoo 19 规范保证 | ❌ 不可靠，常混进 `<tree>`、`attrs` |
| 替代 Snippets | ❌ 不推荐 |

**建议：**

- 日常碎片 → **Snippets**（`Ctrl+Space` → 选「Odoo 19 …」）
- 看到灰色续写 → 按 `Esc` 关掉，不要用其当规范代码

---

## 8. AI 不适合替代的事

这些仍要你自己做（AI 只能辅助）：

| 必须人做 | 原因 |
|---------|------|
| 终端 `-i` / `-u` | AI 不能替你升级模块 |
| 浏览器点一遍验证 | 界面交互、业务感受 |
| 想清楚业务需求 | 「任务要不要审批流」只有你知道 |
| 生产部署、数据库备份 | 环境操作需人工确认 |

---

## 9. 按开发阶段怎么用 AI

| 阶段 | AI 主力 | 次要 |
|------|---------|------|
| **刚入门** | 问工作流、解释报错 | Snippets 练手 |
| **日常改字段/视图** | 卡住时问 Agent | Snippets 为主 |
| **补 security / test** | `@odoo-gen:security` + `@odoo-gen:test` | 审查话术 |
| **做新模块** | `@odoo-gen:module` → 审查 → `-u` | Snippets 微调 |
| **上线前** | 规范审查 + `--test-enable` | `fix-odoo19` 扫一遍 |

---

## 10. 与 Snippets 的分工

| 维度 | Snippets | Agent（AI） |
|------|----------|-------------|
| **速度** | 最快（Tab 展开） | 需对话往返 |
| **范围** | 单片段（字段、视图块） | 整块（模块、安全链） |
| **规范** | 模板已按 Odoo 19 写好 | Skill 约束 + 审查清单 |
| **位置** | 编辑器 `Ctrl+Space` | 聊天框 |
| **典型场景** | `odoo-compute`、`odoo-list-view` | `@odoo-gen:module`、`@odoo-gen:security` |

**口诀：** Snippets 保速度，Agent 保完整和规范；终端 `-u` 保改动生效。

详见 [ODOO19_小白最佳实践.md](./ODOO19_小白最佳实践.md)。

---

## 11. 快速话术索引

| 我想… | 发给 Agent 的话术 |
|------|------------------|
| 不知道下一步 | `请按 ODOO19_开发工作流.md 引导我完成：<需求>` |
| 生成完整模块 | `@odoo-gen:module`（见 odoo-gen 专册） |
| 补权限 | `@odoo-gen:security <模块> <模型>` |
| 写测试 | `@odoo-gen:test <module.model>` |
| 改完怕不规范 | `加载 odoo19-dev-guide skill，审查 <路径>` |
| 升级报错 | 贴完整 traceback + `@odoo-gen:fix-odoo19` |
| 旧语法升级 | `@odoo-gen:fix-odoo19` 扫描 `<目录>` |

---

*与 Snippets、Skill、工作流文档同步维护。*
