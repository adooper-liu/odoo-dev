# demo 模块 · 需求与验收标准（REQ）

> **模块名：** `demo`（DEMO - Task Management）  
> **Odoo 版本：** 19.0  
> **路径：** `/opt/odoo-dev/docs/modules/demo/01_REQ_需求验收标准.md`  
> **流水线：** [ODOO19_模块开发流水线.md](../../ODOO19_模块开发流水线.md) · Gate REQ → DESIGN

---

## 背景

为 Odoo 19 学习与日常开发提供**可运行的示例模块**：覆盖模型、计算字段、工作流按钮、多视图、标签关联、基础权限，并与本仓库 Snippets / Skill / 文档体系对照练习。

**不是**生产级任务管理系统；重点是**教学与流水线演练**。

---

## 用户与场景

| 角色 | 场景 |
|------|------|
| 开发者（你） | 对照文档练工作流 1–8、流水线六阶段 |
| 内部用户（`base.group_user`） | 创建/编辑任务与标签，不能删 |
| 管理员（`base.group_erp_manager`） | 全部 CRUD |

---

## 范围

### 本期做（P0 + P1 已实现）

- 任务模型 `demo.task`：名称、描述、状态、优先级、负责人、截止日期、标签
- 标签模型 `demo.tag`：名称、颜色
- 任务状态流：Draft → In Progress → Done / Cancelled
- 计算字段 `is_overdue`（逾期判定）
- 视图：Tasks 的 kanban / list / form / search；Tags 的 list / form
- 菜单：DEMO → Tasks、Tags
- **完整安全配置（已实现）：`group_demo_user` / `group_demo_manager` + 细化 ACL**
- **Search 视图（已实现）：按负责人/状态/优先级筛选、分组**
- **List 逾期装饰（已实现）：decoration-danger 红色高亮**
- **单元测试（已实现）：`tests/test_demo_task.py`（8 个用例）**
- **Mail 追踪（已实现）：`mail.thread` 继承、活动追踪**
- **时间追踪（已实现）：estimated_hours、effective_hours、progress**
- 预置标签主数据（Urgent / Feature / Bug）

### 本期不做（Out of Scope）

- ir.rule 行级数据隔离（当前仅 ACL 权限）
- 邮件 / 审批 / 提醒通知（已继承 chatter 但未配置自动化）
- 多公司、portal、website
- PDF 报表

---

## 验收标准（必须可测试）

每条可在浏览器或终端**客观验证**；测试步骤见 [05_TEST_测试清单.md](./05_TEST_测试清单.md)。

### P0 — 安装与入口

| # | 验收标准 | 验证方式 |
|---|---------|---------|
| R1 | 模块 `-i demo` 或 `-u demo` 无报错 | 终端 |
| R2 | 主菜单出现 **DEMO**，下有 **Tasks**、**Tags** | 浏览器 |
| R3 | `__manifest__.py` 的 `version` 以 `19.0.` 开头 | 读文件 |

### P0 — 任务 CRUD 与界面

| # | 验收标准 | 验证方式 |
|---|---------|---------|
| R4 | Tasks → list 可新建任务，必填名称 | 浏览器 |
| R5 | Form 可编辑：负责人、优先级、截止日期、描述、标签 | 浏览器 |
| R6 | Kanban 按 **状态** 分列，卡片显示名称、标签、优先级、负责人头像 | 浏览器 |
| R7 | Header 按钮：**Start**（draft）→ **Done**（in_progress）；**Cancel** 在 draft/in_progress 可用 | 浏览器 |
| R8 | `statusbar` 随状态变化正确显示 | 浏览器 |

### P0 — 标签

| # | 验收标准 | 验证方式 |
|---|---------|---------|
| R9 | Tags 菜单可新建/编辑标签（name、color） | 浏览器 |
| R10 | 任务 form 上 `many2many_tags` 可选择标签 | 浏览器 |
| R11 | 安装后存在预置标签 Urgent / Feature / Bug | 浏览器或数据 |

### P0 — 业务逻辑

| # | 验收标准 | 验证方式 |
|---|---------|---------|
| R12 | 截止日期早于今天且状态非 done/cancelled 时，`is_overdue` 为 True | form 或开发者模式 |
| R13 | 任务标记 done 或 cancelled 后，即使过期 `is_overdue` 为 False | 改状态后刷新 |

### P0 — 权限（当前 ACL）

| # | 验收标准 | 验证方式 |
|---|---------|---------|
| R14 | `group_user` 可创建、读、改任务/标签，**不可删** | 非 admin 用户 |
| R15 | `group_erp_manager` 可删任务/标签 | admin 用户 |

### P0 — Odoo 19 规范

| # | 验收标准 | 验证方式 |
|---|---------|---------|
| R16 | 视图用 `<list>`，无 `<tree>`；kanban 用 `t-name="card"` | 读 XML / Agent 审查 |
| R17 | 按钮用 `invisible` 表达式，无 `attrs` / `states` | 读 XML |
| R18 | action 定义在 menuitem **之前** | 读 views.xml |

### P1 — 增强（✅ 已实现）

| # | 验收标准 | 状态 |
|---|---------|------|
| R19 | 完整 Odoo 19 安全（`group_demo_user` / `group_demo_manager` + ACL） | ✅ 已实现 |
| R20 | Search 视图：按负责人/状态/优先级筛选、分组 | ✅ 已实现 |
| R21 | List `decoration-danger="is_overdue"` 逾期行变红 | ✅ 已实现 |
| R22 | `tests/test_demo_task.py` 且 `--test-enable` 通过 | ✅ 已实现 |

---

## 优先级汇总

| 级别 | 数量 | 状态 |
|------|------|------|
| **P0** | R1–R18 | ✅ 已实现 |
| **P1** | R19–R22 | ✅ 已实现（增强版） |

---

## REQ Gate 检查

- [x] 背景与范围已写
- [x] P0 验收标准可测试（共 18 条）
- [x] P1 验收标准已实现（增强功能）
- [x] Out of Scope 已划清
- [x] 业务方/自审签字（单人项目可自勾）

**结论：** REQ Gate ✅ → 可进入 SHIP 交付。

---

## 与方案/实现的对应

| 验收 # | 实现位置 |
|--------|---------|
| R1–R3 | `__manifest__.py` |
| R4–R8 | `models/demo_task.py`、`views/views.xml` |
| R9–R11 | `demo.tag`、`data/demo_data.xml` |
| R12–R13 | `_compute_is_overdue` |
| R14–R15 | `security/demo_groups.xml`、`security/ir.model.access.csv` |
| R16–R18 | `views/views.xml` |
| R19 | `security/demo_groups.xml`、`security/ir.model.access.csv` |
| R20 | `views/views.xml`（search 视图） |
| R21 | `views/views.xml`（decoration-danger） |
| R22 | `tests/test_demo_task.py` |
| Mail/Time | `models/demo_task.py`（`_inherit: mail.thread`）|

---

*下一文档：[05_TEST_测试清单.md](./05_TEST_测试清单.md)*
