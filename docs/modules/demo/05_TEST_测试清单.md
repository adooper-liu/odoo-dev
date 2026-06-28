# demo 模块 · 测试清单（TEST）

> **前置：** [01_REQ_需求验收标准.md](./01_REQ_需求验收标准.md)（P0 + P1：R1–R22 已实现）  
> **路径：** `/opt/odoo-dev/docs/modules/demo/05_TEST_测试清单.md`  
> **流水线 Gate：** TEST 全部 ✅ → 可直接 [SHIP](./06_SHIP_交付清单.md)

---

## 测试环境

```bash
cd /opt/odoo-dev
source .venv/bin/activate

# 升级模块
./odoo/odoo-bin -c odoo19-dev.conf -d odoo -u demo

# 单元测试（R22 / P1，待 tests/ 目录创建后执行）
./odoo/odoo-bin -c odoo19-dev.conf -d odoo -u demo --test-enable --test-tags /demo --stop-after-init
```

| 项 | 值 |
|----|-----|
| 数据库 | `odoo`（按你的 `odoo19-dev.conf` 调整） |
| 测试 URL | 按 conf 中 `http_port` |
| Admin | 用于 R15 |
| 普通用户 | 新建无 ERP Manager 的用户，用于 R14 |

---

## 一、安装与规范（R1–R3、R16–R18）

| # | 用例 | 步骤 | 预期 | 结果 |
|---|------|------|------|------|
| T1 | R1 升级无报错 | 执行 `-u demo` | exit 0，无 traceback | [ ] |
| T2 | R3 版本号 | 打开 `__manifest__.py` | `version` 以 `19.0.` 开头 | [ ] |
| T3 | R16 list/kanban | 读 `views/views.xml` | `<list>`、`t-name="card"`，无 `<tree>` | [ ] |
| T4 | R17 invisible | 读 form header 按钮 | 用 `invisible=`，无 `attrs` | [ ] |
| T5 | R18 action 顺序 | 读 `views.xml` | action 记录在前，menuitem 在后 | [ ] |

**Agent 规范审查（可选）：**

```text
加载 odoo19-dev-guide skill，审查 /opt/odoo-dev/odoo19_custom_addons/demo 是否符合 Odoo 19 规范。
```

| 审查 | 结果 |
|------|------|
| 无 ❌ 阻塞项 | [ ] |

---

## 二、菜单与入口（R2）

| # | 用例 | 步骤 | 预期 | 结果 |
|---|------|------|------|------|
| T6 | R2 主菜单 | 登录 → 看左侧菜单 | 有 **DEMO** | [ ] |
| T7 | R2 子菜单 | 展开 DEMO | 有 **Tasks**、**Tags** | [ ] |

---

## 三、任务功能（R4–R8、R12–R13）

| # | 用例 | 步骤 | 预期 | 结果 |
|---|------|------|------|------|
| T8 | R4 新建任务 | Tasks → list → New | 保存成功，名称必填 | [ ] |
| T9 | R5 编辑字段 | 打开任务 form | 可改负责人、优先级、截止日期、描述、标签 | [ ] |
| T10 | R6 Kanban | Tasks → 切 Kanban | 按状态分列；卡片有名称、标签、优先级、头像 | [ ] |
| T11 | R7 Start | draft 任务点 **Start** | 状态 → In Progress | [ ] |
| T12 | R7 Done | in_progress 点 **Done** | 状态 → Done | [ ] |
| T13 | R7 Cancel | draft 或 in_progress 点 **Cancel** | 状态 → Cancelled | [ ] |
| T14 | R8 statusbar | 上述流转中观察 header | statusbar 与 state 一致 | [ ] |
| T15 | R12 逾期 True | 设截止日期=昨天，状态 draft | `is_overdue` 为真（开发者模式看字段） | [ ] |
| T16 | R13 逾期 False | T15 任务点 Done | `is_overdue` 为假 | [ ] |

---

## 四、标签（R9–R11）

| # | 用例 | 步骤 | 预期 | 结果 |
|---|------|------|------|------|
| T17 | R9 标签 CRUD | Tags → 新建标签 | 可填 name、color | [ ] |
| T18 | R10 任务关联标签 | 任务 form → tag_ids | 可选、可保存 | [ ] |
| T19 | R11 预置数据 | Tags list | 存在 Urgent、Feature、Bug | [ ] |

---

## 五、权限（R14–R15）

| # | 用例 | 步骤 | 预期 | 结果 |
|---|------|------|------|------|
| T20 | R14 user 无删 | 普通用户打开 Tasks | 无删除按钮或删时报错 | [ ] |
| T21 | R14 user 可写 | 普通用户编辑任务 | 可保存 | [ ] |
| T22 | R15 manager 可删 | Admin 删除一条测试任务 | 删除成功 | [ ] |

---

## 六、单元测试（R22 · P1 ✅ 已实现）

> `tests/test_demo_task.py` 已创建，包含 8 个测试用例。

| # | 用例 | 命令 | 预期 | 结果 |
|---|------|------|------|------|
| T23 | R22 单元测试 | `--test-enable --test-tags /demo` | 全部 PASS | [ ] 待执行 |

**测试用例列表：**
```python
tests/test_demo_task.py:
- test_task_creation
- test_action_start
- test_action_done
- test_action_cancel
- test_action_draft
- test_estimated_hours_constraint
- test_progress_computation
- test_is_overdue_computation
```

---

## 七、P1 增强回归（✅ 已实现）

| # | 对应 REQ | 说明 | 状态 |
|---|---------|------|------|
| T24 | R19 | `group_demo_user` / `group_demo_manager` + 细化 ACL | ✅ 已实现 |
| T25 | R20 | search 视图筛选/分组 | ✅ 已实现 |
| T26 | R21 | list 逾期红色 decoration | ✅ 已实现 |

---

## TEST Gate 汇总

### 全部测试（P0 + P1 ✅ 已实现）

| 分组 | 用例 | 状态 |
|------|------|------|
| 安装与规范 | T1–T5 | [ ] 待人工验证 |
| 菜单 | T6–T7 | [ ] 待人工验证 |
| 任务 | T8–T16 | [ ] 待人工验证 |
| 标签 | T17–T19 | [ ] 待人工验证 |
| 权限 | T20–T22 | [ ] 待人工验证 |
| 单元测试 | T23 | [ ] 待执行 |
| P1 增强 | T24–T26 | [ ] 待人工验证 |
| **合计** | T1–T26 | **待验证** |

- [ ] P0 + P1 代码已实现（22+4 条验收标准）
- [ ] 无阻塞 defect 未关闭
- [ ] 规范审查无 ❌（或已修复）

**TEST Gate：** 人工验证通过 → 进入 [06_SHIP_交付清单.md](./06_SHIP_交付清单.md)

---

## 缺陷记录

| ID | 关联 | 描述 | 状态 |
|----|------|------|------|
| | | | |

---

*上一文档：[01_REQ_需求验收标准.md](./01_REQ_需求验收标准.md) · 下一文档：[06_SHIP_交付清单.md](./06_SHIP_交付清单.md)*
