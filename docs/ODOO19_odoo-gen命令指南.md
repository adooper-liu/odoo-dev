# @odoo-gen:* 正确用法指南

> Agent 专用模板生成命令速查手册。在 **Cursor Agent 聊天框**以纯文字发送，不是 Snippets，也不是聊天框 `@` 文件菜单。  
> 路径：`/opt/odoo-dev/docs/ODOO19_odoo-gen命令指南.md`  
> 引用：聊天框输入 `@ODOO19_odoo-gen命令指南.md`

**相关文档：** [ODOO19_小白最佳实践.md](./ODOO19_小白最佳实践.md) · [ODOO19_AI助力总览.md](./ODOO19_AI助力总览.md) · [ODOO19_小白开发指南.md](./ODOO19_小白开发指南.md) · [ODOO19_开发工作流.md](./ODOO19_开发工作流.md) · [SKILL.md](../.cursor/skills/odoo19-dev-guide/SKILL.md)

---

## 目录

1. [使用前必读](#1-使用前必读)
2. [命令速查表](#2-命令速查表)
3. [@odoo-gen:module 完整模块](#3-odoo-genmodule-完整模块)
4. [@odoo-gen:model 单个模型](#4-odoo-genmodel-单个模型)
5. [@odoo-gen:views 视图与菜单](#5-odoo-genviews-视图与菜单)
6. [@odoo-gen:security 安全架构](#6-odoo-gensecurity-安全架构)
7. [@odoo-gen:test 单元测试](#7-odoo-gentest-单元测试)
8. [@odoo-gen:inherit-model 继承模型](#8-odoo-geninherit-model-继承模型)
9. [@odoo-gen:inherit-view 继承视图](#9-odoo-geninherit-view-继承视图)
10. [@odoo-gen:wizard 向导](#10-odoo-genwizard-向导)
11. [@odoo-gen:report PDF 报表](#11-odoo-genreport-pdf-报表)
12. [@odoo-gen:fix-odoo19 语法升级](#12-odoo-genfix-odoo19-语法升级)
13. [规范审查（无独立命令）](#13-规范审查无独立命令)
14. [生成后校验清单](#14-生成后校验清单)
15. [推荐组合工作流](#15-推荐组合工作流)
16. [常见误区](#16-常见误区)

---

## 1. 使用前必读

### 在哪里输入

| 位置 | 能否用 `@odoo-gen:*` |
|------|---------------------|
| **Agent / Chat 聊天框** | ✅ 正确 |
| 代码编辑器 `test.py` | ❌ 无效 |
| 聊天框 `@` 文件菜单 | ❌ 那是选文件，不是本命令 |

### 触发方式（任选其一）

```text
@odoo-gen:module demo_timesheet
```

```text
用 odoo19 模板生成 demo_timesheet 模块，包含 task 和 tag 模型
```

```text
加载 odoo19-dev-guide skill，执行 @odoo-gen:security demo task
```

### 与 Snippets 的分工

| 场景 | 工具 |
|------|------|
| 补 compute、action、单个视图块 | Snippets（`odoo-compute` 等） |
| 完整模块、安全三层、测试套件 | `@odoo-gen:*` |
| 批量修复 tree/attrs 旧语法 | `@odoo-gen:fix-odoo19` |

---

## 2. 命令速查表

| 命令 | 用途 | 输出 |
|------|------|------|
| `@odoo-gen:module` | 完整模块骨架 | 目录树 + manifest + models + security + views [+ tests] |
| `@odoo-gen:model` | 单个模型 | `models/*.py` + 更新 `__init__.py` |
| `@odoo-gen:views` | 视图 + 菜单 | `views/*_views.xml`、`*_menus.xml` |
| `@odoo-gen:security` | 安全架构 | privilege + groups + ACL [+ ir.rule] |
| `@odoo-gen:test` | 单元测试 | `tests/test_*.py` |
| `@odoo-gen:inherit-model` | 扩展已有模型 | `models/<parent>.py` |
| `@odoo-gen:inherit-view` | 视图 xpath 继承 | `views/*_inherit.xml` |
| `@odoo-gen:wizard` | TransientModel 向导 | `wizard/` + 视图 + manifest |
| `@odoo-gen:report` | QWeb PDF 报表 | `report/` |
| `@odoo-gen:fix-odoo19` | 升级 Odoo 16 语法 | 扫描修改现有文件 |

---

## 3. @odoo-gen:module 完整模块

### 适用场景

从零创建可安装的 Odoo 19 模块（模型 + 安全 + 视图 + manifest）。

### 可复制模板

```text
@odoo-gen:module

模块名：demo_timesheet
输出目录：/opt/odoo-dev/odoo19_custom_addons
模型：
- timesheet（name, description, state, user_id, date, hours）
- timesheet_line（timesheet_id, task_name, hours）
depends：["base", "web"]
application：是
with_tests：是
with_demo：否
category：Demo/Timesheet
```

### 参数说明

| 参数 | 必填 | 说明 | 示例 |
|------|------|------|------|
| `module_name` | ✅ | 模块目录名 | `demo_timesheet` |
| `models` | ✅ | 至少 1 个主模型 | `task`, `tag` |
| `addons_path` | ✅ | 输出根目录 | `odoo19_custom_addons/` |
| `depends` | — | 依赖模块 | `["base", "web"]` |
| `with_tests` | — | 是否生成 tests/ | `是` / `否` |
| `with_demo` | — | 是否生成 demo/ | `是` / `否` |
| `category` | — | manifest category | `Real Estate/Brokerage` |

### Agent 执行顺序

1. 创建标准目录树（§2.1）
2. 写 `__manifest__.py`（`version: 19.0.1.0.0`）
3. 对每个 model → `@odoo-gen:model`
4. → `@odoo-gen:security`
5. → `@odoo-gen:views`
6. 若 `with_tests` → `@odoo-gen:test`
7. 执行 [§14 校验清单](#14-生成后校验清单)

### 输出结构

```
<module_name>/
├── __init__.py
├── __manifest__.py
├── models/
│   ├── __init__.py
│   └── *.py
├── security/
│   ├── ir.model.access.csv
│   ├── <module>_groups.xml
│   └── <module>_security.xml    # 可选
├── views/
│   ├── <module>_menus.xml
│   └── <module>_views.xml
├── tests/                         # 可选
└── static/description/icon.png
```

### 安装验证

```bash
cd /opt/odoo-dev && source .venv/bin/activate
./odoo/odoo-bin -c odoo19-dev.conf -d odoo -i <模块名>
```

---

## 4. @odoo-gen:model 单个模型

### 适用场景

在已有模块中新增模型，或单独生成模型文件。

### 可复制模板

```text
@odoo-gen:model

_name：demo.project
ModelName：DemoProject
模块：demo
描述：Demo Project
字段：
- name: Char, required, index
- description: Text
- state: Selection(draft/done), default draft, index
- user_id: Many2one res.users, index
- task_ids: One2many demo.task, inverse task_id
输出：/opt/odoo-dev/odoo19_custom_addons/demo/models/demo_project.py
更新 models/__init__.py
```

### 参数说明

| 参数 | 必填 | 说明 |
|------|------|------|
| `_name` | ✅ | 完整模型名 `module.model` |
| `ModelName` | ✅ | Python 类名 |
| `fields` | ✅ | 字段名、类型、约束 |
| `模块` | ✅ | 所属模块目录名 |

### Agent 必须遵守

- 属性顺序：私有属性 → 字段 → `models.Constraint` → compute → constrains → onchange → CRUD → action
- Many2one 加 `index=True`
- **禁止** `_sql_constraints`，用 `models.Constraint`
- **禁止** onchange 承载业务逻辑

---

## 5. @odoo-gen:views 视图与菜单

### 适用场景

为已有模型生成 list/form/kanban/search 视图及菜单动作。

### 可复制模板

```text
@odoo-gen:views demo.task list,form,kanban,search

模块：demo
字段与 demo.task 模型一致（name, state, priority, user_id, date_deadline, tag_ids）
view_mode：kanban,list,form
输出：
- views/demo_task_views.xml
- views/demo_menus.xml（若无则新建，或合并到 views.xml）
```

### 视图类型参数

`list` · `form` · `kanban` · `search`（逗号分隔，默认 `list,form,search`）

### Odoo 19 强制语法

| 视图 | 要求 |
|------|------|
| List | 根元素 `<list>`，id `view_<model>_list` |
| Form | `invisible="state != 'draft'"`，非 attrs/states |
| Kanban | `<t t-name="card">`，非 kanban-box |
| Menu | **先** `<record action>`，**后** `<menuitem>` |
| view_mode | `kanban,list,form`，非 tree |

---

## 6. @odoo-gen:security 安全架构

### 适用场景

配置 privilege、groups、ACL、记录规则（行级隔离）。

### 可复制模板

```text
@odoo-gen:security demo task

模块：demo
manifest category：Demo/Tasks
模型：demo.task, demo.tag

要求：
- Odoo 19：res.groups.privilege + privilege_id（非 category_id 直挂 group）
- group_user（Agent）：demo.task/demo.tag 可 CRU，不可删
- group_manager：全部模型 CRUD
- ir.rule：Agent 只能看 user_id = 自己 或 user_id 为空的 task
- 更新 security/ 与 __manifest__.py（security 排在 views 之前）
```

### Odoo 19 安全三层

```
manifest "category" → base.module_category_*
        ↓
res.groups.privilege（privilege_<module>）
        ↓
res.groups（group_user / group_manager，privilege_id 关联）
        ↓
ir.model.access.csv（每个 _name 至少一条）
        ↓
ir.rule（可选，行级 domain_force）
```

### ACL 默认策略

| 角色 | 读 | 写 | 创建 | 删 |
|------|----|----|------|-----|
| user | ✅ | ✅ | ✅ | ❌ |
| manager | ✅ | ✅ | ✅ | ✅ |

---

## 7. @odoo-gen:test 单元测试

### 适用场景

为核心业务路径编写 `TransactionCase` 测试。

### 可复制模板

```text
@odoo-gen:test demo.task

模块：demo
模型：demo.task
覆盖：
- test_create_task
- test_action_start / test_action_done / test_action_cancel
- test_is_overdue_compute（若有）
- test_cannot_delete_non_draft（若有 ondelete 限制）
要求：setUpClass 自建数据，不依赖 demo；@tagged("post_install", "-at_install")
```

### 运行

```bash
./odoo/odoo-bin -c odoo19-dev.conf -d odoo -i demo --test-enable --test-tags /demo
```

### 禁止项

- `cr.commit()`
- `cr.execute()`
- 依赖 demo 数据存在
- 在根 `__init__.py` import tests

---

## 8. @odoo-gen:inherit-model 继承模型

### 可复制模板

```text
@odoo-gen:inherit-model res.partner

模块：demo
新增字段：
- demo_task_ids: One2many demo.task, inverse partner_id（若模型有该字段）
或
- x_demo_note: Char
单独文件：models/res_partner.py
更新 models/__init__.py
```

### 规则

- 每个 inherited 模型单独一个文件
- 只增字段/方法，不删 core 字段
- CRUD 重写必须 `return super()...`
- 删除检查用 `@api.ondelete(at_uninstall=False)`

---

## 9. @odoo-gen:inherit-view 继承视图

### 可复制模板

```text
@odoo-gen:inherit-view

模块：demo
父视图：base.view_partner_form
模型：res.partner
操作：在 //field[@name='name'] 之后添加 demo_task_ids
xml id：view_partner_form_inherit_demo
```

### xpath position

`inside` · `replace` · `before` · `after` · `attributes`

---

## 10. @odoo-gen:wizard 向导

### 可复制模板

```text
@odoo-gen:wizard demo.task.bulk.done DemoTaskBulkDoneWizard

模块：demo
功能：批量将选中的 demo.task 标记为 done
字段：task_ids (Many2many demo.task)
含：wizard Python、form 视图、action、manifest 更新、transient 模型 ACL
```

### 输出

- `wizard/<name>.py` — `TransientModel` + `action_confirm`
- `wizard/<name>_views.xml` — form + action
- manifest 注册 wizard 与 security

---

## 11. @odoo-gen:report PDF 报表

### 可复制模板

```text
@odoo-gen:report demo.task "Task Summary Report"

模块：demo
内容：任务名称、状态、负责人、截止日期
含：report/demo_reports.xml（ir.actions.report）
    report/demo_templates.xml（QWeb，t-call="web.external_layout"）
绑定到 demo.task 打印菜单
```

---

## 12. @odoo-gen:fix-odoo19 语法升级

### 可复制模板

```text
@odoo-gen:fix-odoo19

扫描目录：/opt/odoo-dev/odoo19_custom_addons/demo
修复项：
- <tree> → <list>
- view_mode tree → list
- view_*_tree xml id → view_*_list
- attrs/states → invisible/readonly/required 表达式
- t-name="kanban-box" → t-name="card"
- _sql_constraints → models.Constraint
- menu 在 action 之前 → 调换顺序
修复后列出变更文件清单
```

### 替换对照表

| 遗留（Odoo ≤16） | Odoo 19 |
|-----------------|---------|
| `<tree>` | `<list>` |
| `view_mode="tree,form"` | `view_mode="list,form"` |
| `view_*_tree` | `view_*_list` |
| `attrs="{'invisible': [...]}"` | `invisible="表达式"` |
| `states="draft"` | `invisible="state != 'draft'"` |
| `t-name="kanban-box"` | `t-name="card"` |
| `_sql_constraints` | `models.Constraint(...)` |
| menu 先于 action | action 先于 menu |

---

## 13. 规范审查（无独立命令）

没有 `@odoo-gen:review`，使用以下话术：

### 审查整个模块

```text
加载 odoo19-dev-guide skill，审查 /opt/odoo-dev/odoo19_custom_addons/demo 是否符合 Odoo 19 规范。

按 @ODOO19_odoo-gen命令指南.md §14 校验清单逐项输出：
- ✅ 通过项
- ❌ 违规项（文件路径 + 行号/说明）
- 🔧 修复建议（可直接执行的 @odoo-gen 命令）
```

### 审查单个文件

```text
审查 odoo19_custom_addons/demo/models/demo_task.py 是否符合 Odoo 19 规范，
对照 SKILL.md §4–§19 与 §14 校验清单。
```

---

## 14. 生成后校验清单

执行任意 `@odoo-gen:*` 后，Agent 必须自检：

- [ ] `version` 以 `19.0.` 开头
- [ ] 每个 `_name` 在 `ir.model.access.csv` 有 ACL
- [ ] manifest `data` 顺序：**security → views → data**
- [ ] XML 中 **action 先于 menuitem**
- [ ] 无 `<tree>` / `attrs` / `states` / `kanban-box`
- [ ] SQL 约束用 `models.Constraint`，非 `_sql_constraints`
- [ ] 安全组用 `res.groups.privilege` + `privilege_id`
- [ ] 无 onchange 业务逻辑
- [ ] 无 `cr.commit()` / 无拼接 SQL
- [ ] 翻译用 `_("...", arg)` 格式
- [ ] 测试不依赖 demo 数据
- [ ] 根 `__init__.py` 未 import tests

---

## 15. 推荐组合工作流

### 流程 A：全新模块

```text
1. @odoo-gen:module          → 完整骨架
2. 终端 -i 模块名             → 安装验证
3. 规范审查话术               → 发现问题
4. @odoo-gen:fix-odoo19      → 若有旧语法
5. -u 模块名 --test-enable   → 升级 + 测试
```

### 流程 B：完善现有 demo 模块

```text
1. @odoo-gen:security demo task
2. @odoo-gen:test demo.task
3. 规范审查 demo 模块
4. -u demo --test-enable --test-tags /demo
```

### 流程 C：Snippets + Agent 混合

```text
1. @odoo-gen:module（骨架）
2. 编辑器 Snippets 补业务细节（odoo-compute、odoo-action）
3. 规范审查
```

---

## 16. 常见误区

| 误区 | 正确做法 |
|------|---------|
| 在 `.py` 文件里写 `@odoo-gen:module` | 在 **Agent 聊天框**发送 |
| 聊天框 `@odoo-gen` 弹出文件列表 | `@odoo-gen` 是**普通文字**，不是 `@` 引用 |
| 用 Snippets 生成完整模块 | 用 `@odoo-gen:module` |
| 安全组 `category_id` 直挂 `res.groups` | Odoo 19 用 `res.groups.privilege` |
| 期望 `@odoo-gen:review` 存在 | 用 [§13 审查话术](#13-规范审查无独立命令) |
| 生成后不跑 `-i`/`-u` | 必须安装/升级模块才能验证 |

---

## 附录：demo 模块快速示例

一次性完善当前 `demo` 模块，复制发送：

```text
@odoo-gen:security demo task

模型：demo.task, demo.tag
category：Demo/Tasks
Agent 规则：task 仅看自己 user_id 的记录

然后 @odoo-gen:test demo.task

最后审查 /opt/odoo-dev/odoo19_custom_addons/demo，
按 §14 校验清单输出报告。
```

---

*与 `.cursor/skills/odoo19-dev-guide/SKILL.md` §21 同步。*
