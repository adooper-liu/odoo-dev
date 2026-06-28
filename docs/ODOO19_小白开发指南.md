# Odoo 19 小白开发指南

> 本仓库日常开发速查手册。Snippets 负责代码碎片，Skill 负责完整生成与规范审查。  
> 路径：`/opt/odoo-dev/docs/ODOO19_小白开发指南.md`  
> **不知道下一步写什么？→ [ODOO19_开发工作流.md](./ODOO19_开发工作流.md)**  
> **从需求到交付？→ [ODOO19_模块开发流水线.md](./ODOO19_模块开发流水线.md)**  
> **想确认高效做法？→ [ODOO19_小白最佳实践.md](./ODOO19_小白最佳实践.md)**  
> **想了解 AI 能干什么？→ [ODOO19_AI助力总览.md](./ODOO19_AI助力总览.md)**  
> **学界面布局？→ [ODOO19_网页布局与可视化.md](./ODOO19_网页布局与可视化.md)**  
> 在 Cursor 聊天框输入 `@ODOO19_小白开发指南.md` 可引用全文。

---

## 目录

0. **[开发工作流（编码：不知道写什么时先看）](./ODOO19_开发工作流.md)**
0a. **[模块开发流水线（项目：需求→交付）](./ODOO19_模块开发流水线.md)**
0b. **[小白最佳实践](./ODOO19_小白最佳实践.md)** · **[AI 助力总览](./ODOO19_AI助力总览.md)** · **[网页布局与可视化](./ODOO19_网页布局与可视化.md)**
1. [三种工具怎么选](#1-三种工具怎么选)
2. [环境启动](#2-环境启动)
3. [VS Code Snippets（日常编码）](#3-vs-code-snippets日常编码)
4. [Skill 命令 @odoo-gen:*（复杂场景）](#4-skill-命令-odoo-gen复杂场景)
5. [规范审查](#5-规范审查)
6. [Odoo 19 防错要点](#6-odoo-19-防错要点)
7. [模块目录规范](#7-模块目录规范)
8. [常用终端命令](#8-常用终端命令)
9. [资源文件位置](#9-资源文件位置)
10. [推荐工作流](#10-推荐工作流)

---

## 1. 三种工具怎么选

| 你想做什么 | 用什么 | 在哪里操作 |
|-----------|--------|-----------|
| 补一个 compute、action、单个视图 | **Snippets** | 代码编辑器 `.py` / `.xml` |
| 从零生成完整模块、安全、测试 | **Skill** `@odoo-gen:*` | **Agent 聊天框**（纯文字发送） |
| 审查代码是否符合 Odoo 19 规范 | **Skill** 审查指令 | Agent 聊天框 |
| 让 AI 读某个文件 | Cursor `@文件名` | Agent 聊天框（**不是** Snippets） |

**常见误区：**

- 聊天框 `@odoo-` 弹出的是**项目文件列表**，不是 Snippet。
- 编辑器里灰色幽灵文字是 **Cursor AI 补全**，不是 Snippet；用 `Ctrl+Space` 选「Odoo 19 …」项。
- `@odoo-gen:module` 是发给 Agent 的**文字命令**，不是 Cursor 的 `@` 菜单。

---

## 2. 环境启动

```bash
cd /opt/odoo-dev
source .venv/bin/activate

# 启动（按你的配置调整）
./odoo/odoo-bin -c odoo19-dev.conf -d odoo

# 安装/升级模块
./odoo/odoo-bin -c odoo19-dev.conf -d odoo -i demo
./odoo/odoo-bin -c odoo19-dev.conf -d odoo -u demo

# 跑测试
./odoo/odoo-bin -c odoo19-dev.conf -d odoo -i demo --test-enable --test-tags /demo
```

**自定义模块目录：** `/opt/odoo-dev/odoo19_custom_addons/`

**用 Cursor 打开：** 必须打开文件夹 `/opt/odoo-dev`（工作区根），Snippets 才会加载。

---

## 3. VS Code Snippets（日常编码）

**文件位置：** `.vscode/odoo19.code-snippets`（必须在 `.vscode/` 根目录，不能放子文件夹）

### 使用步骤

1. 在 `.py` / `.xml` / `.csv` 文件中输入触发词（如 `odoo-model-class`）
2. 按 **`Ctrl+Space`** 打开补全
3. 选择描述含 **「Odoo 19」** 的项（方块图标）
4. 按 **`Tab`** 展开，继续 Tab 跳转占位符

**备选：** `Ctrl+Shift+P` → `Snippets: Insert Snippet` → 搜 `odoo-`

### 核心 13 个触发词

| 触发词 | 用途 | 文件类型 |
|--------|------|---------|
| `odoo-model-class` | 模型类骨架（插入已有 .py） | Python |
| `odoo-model` | 完整模型文件（含 import） | Python |
| `odoo-compute` | 计算字段 + depends | Python |
| `odoo-constraint` | Python 约束 | Python |
| `odoo-sql-constraint` | `models.Constraint` | Python |
| `odoo-action` | `action_*` 方法 | Python |
| `odoo-onchange` | 表单 UI 辅助（禁止业务逻辑） | Python |
| `odoo-test` | 单元测试类 | Python |
| `odoo-manifest` | `__manifest__.py` | Python |
| `odoo-list-view` | List 视图（`<list>`） | XML |
| `odoo-form-view` | Form 视图 | XML |
| `odoo-kanban-view` | Kanban（`t-name="card"`） | XML |
| `odoo-search-view` | Search 视图块 | XML |
| `odoo-menu` | 菜单 + 动作（action 先于 menu） | XML |
| `odoo-acl` | ACL CSV | CSV |
| `odoo-groups` | privilege + groups（Odoo 19） | XML |
| `odoo-rule` | 记录规则 ir.rule | XML |
| `odoo-data-record` | XML 数据 record | XML |

> 完整列表见 Skill §20 或 `.vscode/odoo19.code-snippets`

---

## 4. Skill 命令 @odoo-gen:*（复杂场景）

> **完整专册：** [ODOO19_odoo-gen命令指南.md](./ODOO19_odoo-gen命令指南.md)（可复制模板、参数说明、校验清单）

在 **Agent 聊天框**复制发送以下模板（按需改参数）。

### 4.1 生成完整模块

```text
@odoo-gen:module

模块名：my_module
输出目录：/opt/odoo-dev/odoo19_custom_addons
模型：
- task（name, description, state, user_id, date_deadline）
- tag（name, color）
depends：["base", "web"]
with_tests：是
with_demo：否
```

### 4.2 只生成安全架构

```text
@odoo-gen:security demo task

要求：
- manifest category：Demo/Tasks
- Odoo 19：res.groups.privilege + privilege_id
- user 组：CRU 不可删；manager 组：CRUD
- Agent 只能看自己的记录（user_id 规则）
- 更新 __manifest__.py，security 排在 views 之前
```

### 4.3 只生成模型

```text
@odoo-gen:model

_name：demo.project
ModelName：DemoProject
模块：demo
字段：name(Char,必填), state(Selection), user_id(Many2one)
输出：/opt/odoo-dev/odoo19_custom_addons/demo/models/demo_project.py
更新 models/__init__.py
```

### 4.4 只生成视图

```text
@odoo-gen:views demo.task list,form,kanban,search

模块：demo
字段与 demo.task 模型一致
view_mode：kanban,list,form
```

### 4.5 只生成测试

```text
@odoo-gen:test demo.task

覆盖：create、action_start、action_done
setUpClass 自建数据，不依赖 demo
```

### 4.6 继承

```text
@odoo-gen:inherit-model res.partner
模块：demo
新增：demo_task_ids(One2many)

@odoo-gen:inherit-view
父视图：base.view_partner_form
在 name 后添加 demo_task_ids
```

### 4.7 向导 / 报表

```text
@odoo-gen:wizard demo.task.bulk.done DemoTaskBulkDoneWizard

@odoo-gen:report demo.task "Task Summary Report"
```

### 4.8 修复 Odoo 16 遗留语法

```text
@odoo-gen:fix-odoo19

扫描：/opt/odoo-dev/odoo19_custom_addons/demo
修复：tree→list、attrs/states→invisible、kanban-box→card、_sql_constraints→models.Constraint
```

### 命令速查表

| 命令 | 用途 |
|------|------|
| `@odoo-gen:module` | 完整模块骨架 |
| `@odoo-gen:model` | 单个模型 |
| `@odoo-gen:views` | 视图 + 菜单 |
| `@odoo-gen:security` | privilege + ACL + rule |
| `@odoo-gen:test` | 单元测试 |
| `@odoo-gen:inherit-model` | Python 继承 |
| `@odoo-gen:inherit-view` | 视图 xpath |
| `@odoo-gen:wizard` | 向导 |
| `@odoo-gen:report` | PDF 报表 |
| `@odoo-gen:fix-odoo19` | 批量升级语法 |

---

## 5. 规范审查

没有单独的 `@odoo-gen:review`，用以下模板：

### 审查整个模块

```text
加载 odoo19-dev-guide skill，审查 /opt/odoo-dev/odoo19_custom_addons/demo 是否符合 Odoo 19 规范。

按 SKILL.md §21 校验清单逐项输出：
- ✅ 通过项
- ❌ 违规项（文件路径 + 说明）
- 🔧 修复建议
```

### 审查单个文件

```text
审查 odoo19_custom_addons/demo/models/demo_task.py 是否符合 Odoo 19 规范。
```

---

## 6. Odoo 19 防错要点

| 错误写法（≤16） | Odoo 19 正确写法 |
|----------------|-----------------|
| `<tree>` | `<list>` |
| `view_mode="tree,form"` | `view_mode="list,form"` |
| `states="draft"` | `invisible="state != 'draft'"` |
| `attrs="{'invisible': [...]}"` | `invisible="条件表达式"` |
| `t-name="kanban-box"` | `t-name="card"` |
| `_sql_constraints` | `models.Constraint(...)` |
| `res.groups` 直挂 `category_id` | `res.groups.privilege` + `privilege_id` |
| menu 在 action 之前 | **先 action，后 menuitem** |
| onchange 写业务逻辑 | 业务放 compute / constraint / CRUD |
| 测试里 `cr.commit()` | 禁止 |
| 测试依赖 demo 数据 | `setUpClass` 自建数据 |

---

## 7. 模块目录规范

```
my_module/
├── __init__.py
├── __manifest__.py          # version 以 19.0. 开头
├── models/
│   ├── __init__.py
│   └── my_model.py
├── views/
│   ├── my_module_menus.xml  # action 先于 menu
│   └── my_module_views.xml
├── security/
│   ├── ir.model.access.csv
│   ├── my_module_groups.xml # privilege + groups
│   └── my_module_security.xml  # ir.rule（可选）
├── data/
├── demo/
├── tests/
│   ├── __init__.py
│   └── test_my_model.py
└── static/description/icon.png
```

**manifest `data` 加载顺序：** security → views/menus → data

**`__manifest__.py` 示例关键字段：**

```python
{
    "name": "My Module",
    "version": "19.0.1.0.0",
    "category": "My Category/Subcategory",  # 自动生成 module_category xml_id
    "depends": ["base", "web"],
    "data": [
        "security/ir.model.access.csv",
        "security/my_module_groups.xml",
        "views/my_module_menus.xml",
        "views/my_module_views.xml",
    ],
    "license": "LGPL-3",
    "installable": True,
}
```

---

## 8. 常用终端命令

| 操作 | 命令 |
|------|------|
| 安装模块 | `odoo-bin -c odoo19-dev.conf -d odoo -i 模块名` |
| 升级模块 | `odoo-bin -c odoo19-dev.conf -d odoo -u 模块名` |
| 启用测试 | 加 `--test-enable --test-tags /模块名` |
| XML 热重载 | 启动加 `--dev=xml` |
| 新库含 demo | 加 `--with-demo` |

---

## 9. 资源文件位置

| 资源 | 路径 |
|------|------|
| **本指南（日常速查）** | `docs/ODOO19_小白开发指南.md` |
| **开发工作流（引导下一步）** | `docs/ODOO19_开发工作流.md` |
| **@odoo-gen 命令专册** | `docs/ODOO19_odoo-gen命令指南.md` |
| VS Code Snippets | `.vscode/odoo19.code-snippets` |
| Skill 主文件 | `.cursor/skills/odoo19-dev-guide/SKILL.md` |
| 代码模板 | `.cursor/skills/odoo19-dev-guide/references/templates.md` |
| API 速查 | `.cursor/skills/odoo19-dev-guide/references/api_reference.md` |
| 自定义模块 | `odoo19_custom_addons/` |
| 官方教程 | https://www.odoo.com/documentation/19.0/developer/tutorials.html |

---

## 10. 推荐工作流

> **完整分步引导（8 条工作流 + 决策图）：** [ODOO19_开发工作流.md](./ODOO19_开发工作流.md)

### 新手：第一个模型

```
1. Agent：@odoo-gen:module ...（或手动建目录 + Snippets 拼骨架）
2. 编辑器：odoo-model-class、odoo-list-view、odoo-form-view
3. 终端：odoo-bin -i 模块名
4. Agent：审查模块是否符合 Odoo 19 规范
5. 终端：--test-enable 跑测试
```

### 日常：改现有模块

```
1. Snippets 补方法/视图碎片
2. 终端：-u 模块名 升级
3. 有问题 → Agent 发错误信息 + @odoo-gen:fix-odoo19
```

### 在 Cursor 中快速引用本指南

- 聊天框输入：`@ODOO19_小白开发指南.md`
- 或说：`按 docs/ODOO19_小白开发指南.md 执行`

---

*最后更新：与 `.cursor/skills/odoo19-dev-guide` 及 `.vscode/odoo19.code-snippets` 同步。*
