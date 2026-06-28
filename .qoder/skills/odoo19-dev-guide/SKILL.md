---
name: odoo19-dev-guide
description: >
  Odoo 19 完整开发规范与最佳实践，基于官方教程与 Coding Guidelines 提炼。
  触发词：创建 Odoo 模块、Odoo 19 开发、Odoo XML 视图、Odoo 模型开发、Odoo 错误排查、Odoo 安全配置、Odoo 单元测试、@odoo-gen。
  此技能应在以下请求时使用：用户需要创建 Odoo 19 模块、调试 Odoo 错误、配置安全规则、编写单元测试、生成完整模块模板、或需要 Odoo 19 开发规范。
  日常编码片段见 .vscode/odoo19.code-snippets；复杂场景使用 §21 模板生成命令。
---

# Odoo 19 开发代码规范

> **来源：** 基于 [Odoo 19.0 Developer Tutorials](https://www.odoo.com/documentation/19.0/developer/tutorials.html) 与 [Official Coding Guidelines](https://www.odoo.com/documentation/19.0/contributing/development/coding_guidelines.html) 提炼。
> **适用：** Odoo 19 自定义模块（Community / Enterprise）。
> **分工：** VS Code Snippets → 日常编码碎片；本 Skill §21 命令 → 复杂场景完整生成。

---

## 文档索引（官方教程对应关系）

| 官方教程 | URL 路径 | Skill 章节 | Snippets / 命令 |
|---------|---------|-----------|----------------|
| Setup guide | `developer/tutorials/setup_guide.html` | §1 | — |
| Server framework 101（Ch1–15） | `developer/tutorials/server_framework_101.html` | §2–§8、§16 | 核心 13 + 扩展 |
| Define module data | `developer/tutorials/define_module_data.html` | §9 | `odoo-data-record` |
| Restrict access to data | `developer/tutorials/restrict_data_access.html` | §10 | `odoo-groups`、`odoo-acl`、`odoo-rule` |
| Safeguard your code with unit tests | `developer/tutorials/unit_tests.html` | §11 | `odoo-test` |
| Write importable modules | `developer/tutorials/importable_modules.html` | §12 | —（纯 XML 模块，Skill §21） |
| Reuse code with mixins | `developer/tutorials/mixins.html` | §23 | —（Skill 查阅） |
| Build PDF Reports | `developer/tutorials/pdf_reports.html` | §13 | `odoo-report` |
| Discover the web framework (OWL) | `developer/tutorials/discover_js_framework.html` | §14 | —（Skill 查阅） |
| Build a website theme | `developer/tutorials/website_theme.html` | §24 | —（Skill 查阅） |
| Coding guidelines | `contributing/development/coding_guidelines.html` | 全文 | — |

---

## §1 环境与运行

### 1.1 推荐开发方式

- 源码安装（source install），Python 3.10+，PostgreSQL，Git 管理 `odoo/odoo`、`odoo/enterprise`（如适用）、自定义 addons。
- 启动示例：

```bash
./odoo-bin --addons-path="addons/,../enterprise/,../custom_addons" -d mydb
```

### 1.2 常用 CLI 参数

| 参数 | 用途 |
|------|------|
| `-d` | 指定数据库 |
| `--addons-path` | 模块搜索路径（逗号分隔） |
| `-i module` | 安装模块 |
| `-u module` | 升级模块 |
| `--test-enable` | 启用单元测试 |
| `--test-tags` | 过滤测试 |
| `--with-demo` | 新库安装 demo 数据 |

### 1.3 Lint 与 PEP8

官方忽略：`E501`（行宽）、`E301`、`E302`。推荐行宽 88（Black 风格）。

---

## §2 模块结构（强制）

### 2.1 标准目录

```
<module_name>/
├── __init__.py
├── __manifest__.py
├── models/
│   ├── __init__.py
│   └── *.py
├── views/
│   ├── *_views.xml
│   └── *_menus.xml
├── security/
│   ├── ir.model.access.csv
│   ├── *_groups.xml
│   └── *_security.xml
├── data/
├── demo/
├── report/
├── wizard/
├── controllers/
├── static/description/icon.png
└── tests/
```

### 2.2 命名与权限

- 文件名：仅 `[a-z0-9_]`，目录 `755`、文件 `644`。
- 社区模块建议公司前缀（如 `mycompany_crm`）。
- **禁止**在模块根目录放 `models.py` / `api.py` / `fields.py`。

### 2.3 `__init__.py`

- 根 `__init__.py` 只 import 子包。
- **禁止**在根 `__init__.py` import `tests`。

---

## §3 `__manifest__.py`

- `version` 必须以 `19.0.` 开头。
- `data` 加载顺序：**security → views/menus → data**。
- Demo 放 `demo` 键，**禁止**在业务代码/测试中依赖 demo 数据。

---

## §4–§19 核心规范

完整规范见上文各节；关键要点（均已对照 [Odoo 19 官方教程](https://www.odoo.com/documentation/19.0/developer/tutorials.html) 核实）：

- 模型属性顺序：私有属性 → 字段 → SQL 约束 → compute → constrains/onchange → CRUD → action
- Many2one 高频 JOIN 建议 `index=True`
- Onchange **仅** UI 辅助（Ch8 明确禁止承载业务逻辑），业务逻辑放 compute/constraint/CRUD
- 视图：`<list>` 根元素（Ch6），`invisible`/`readonly`/`required` 表达式（Ch11），Kanban `t-name="card"`（Ch14）
- SQL 约束：`models.Constraint(...)` 作为**类属性**定义（Ch10 官方示例），非 `_sql_constraints`，也非 `_constraints` 列表
- 删除检查：优先 `@api.ondelete(at_uninstall=False)`（Ch12），非直接重写 `unlink`
- 安全组（Odoo 19 新）：`res.groups.privilege` + `privilege_id`，**非** `res.groups.category_id`（Restrict access 教程）
- manifest 需设 `"category"` 以自动生成 `base.module_category_*` xml_id
- 每个自定义模型至少一条 ACL；记录规则用 `ir.rule` + `domain_force`
- 测试：`TransactionCase` + `@tagged("post_install", "-at_install")`，禁止 `cr.commit()`，禁止依赖 demo 数据

---

## §20 VS Code Snippets（日常编码）

**位置：** `/opt/odoo-dev/.vscode/odoo19.code-snippets`（31 片段 / 32 触发词）

**重要：** 文件必须直接在 `.vscode/` 下（**不能**放 `.vscode/snippets/` 子目录，否则 VS Code/Cursor 不会加载）。

### 核心 13 个（日常最常用）

| 触发词 | 展开内容 | 语言 |
|--------|---------|------|
| `odoo-model-class` | 模型类骨架（含分区注释，插入已有 .py） | Python |
| `odoo-list-view` | List 视图完整 XML（`<list>` 非 `<tree>`） | XML |
| `odoo-form-view` | Form 视图完整 XML（header/sheet/invisible） | XML |
| `odoo-kanban-view` | Kanban 视图完整 XML（`t-name="card"`） | XML |
| `odoo-search-view` | Search 视图 record 块 | XML |
| `odoo-menu` | 菜单 + 动作完整 XML（action 先于 menu） | XML |
| `odoo-manifest` | `__manifest__.py` 模板 | Python |
| `odoo-acl` | ACL CSV 模板 | plaintext |
| `odoo-compute` | 计算字段 + `@api.depends` | Python |
| `odoo-constraint` | `@api.constrains` Python 约束 | Python |
| `odoo-sql-constraint` | `models.Constraint` SQL 约束 | Python |
| `odoo-action` | `action_*` 业务方法 | Python |
| `odoo-test` | `TransactionCase` 单元测试类 | Python |

### 扩展片段（按需使用）

| 触发词 | 展开内容 | 语言 |
|--------|---------|------|
| `odoo-model` | 完整模型文件（import + 类 + 分区） | Python |
| `odoo-inherit` | `_inherit` 扩展模型 | Python |
| `odoo-inverse` | 可写计算字段 inverse | Python |
| `odoo-onchange` | `@api.onchange`（仅 UI） | Python |
| `odoo-ondelete` | `@api.ondelete` 删除检查 | Python |
| `odoo-create` / `odoo-write` | CRUD 重写 | Python |
| `odoo-wizard` | TransientModel 向导 | Python |
| `odoo-controller` | HTTP 路由 | Python |
| `odoo-field-char/m2o/o2m/m2m` | 常用字段单行 | Python |
| `odoo-menu-action` | 同 `odoo-menu`（别名） | XML |
| `odoo-inherit-view` | 视图 xpath 继承 record 块 | XML |
| `odoo-groups` / `odoo-rule` | 安全组 / 记录规则 | XML |
| `odoo-data-record` / `odoo-report` | 数据 record / PDF 报表 | XML |

### Snippets vs Skill 分工

| 场景 | 工具 |
|------|------|
| 补 compute、单个视图块、ACL 行 | **Snippets**（毫秒级） |
| 新建完整模块、多模型联动、继承链 | **Skill §21** `@odoo-gen:*` |
| 错误排查、规范审查、架构决策 | **Skill 全文** |

---

## §21 模板生成命令（Agent 专用）

用户说 **「@odoo-gen:xxx」** 或 **「用 odoo19 模板生成 xxx」** 时，加载本 skill 并按对应命令执行。

### 命令速查

| 命令 | 用途 | 参考模板 |
|------|------|---------|
| `@odoo-gen:module` | 生成完整模块骨架 | `references/templates.md` → 完整模块结构 |
| `@odoo-gen:model` | 生成单个模型 + `models/__init__.py` 更新 | Python 模型模板 |
| `@odoo-gen:views` | 生成 list/form/kanban/search + menu/action | XML 视图模板 |
| `@odoo-gen:security` | 生成 groups + ACL + ir.rule | 安全配置模板 |
| `@odoo-gen:test` | 生成 tests/ 测试文件 | 单元测试模板 |
| `@odoo-gen:inherit-model` | 扩展已有模型 | 继承模板 → Python |
| `@odoo-gen:inherit-view` | 视图 xpath 继承 | 继承模板 → 视图 |
| `@odoo-gen:wizard` | TransientModel + form 视图 | §2.1 wizard/ + odoo-wizard snippet |
| `@odoo-gen:report` | QWeb PDF 报表 | §13 |
| `@odoo-gen:fix-odoo19` | 扫描并修复 Odoo 16 遗留语法 | §16、§17 |
| `@odoo-gen:commit` | 生成 Git commit 消息 | — |
| `@odoo-gen:docs` | 生成 README/API 文档 | — |
| `@odoo-gen:dashboard` | 生成项目状态报告 | — |
| `@odoo-gen:test-run` | 生成并执行测试 | — |

---

### `@odoo-gen:module`

**触发示例：** `@odoo-gen:module mycompany_tasks`，或「创建一个名为 estate 的 Odoo 19 模块」

**必填参数：**

| 参数 | 说明 | 示例 |
|------|------|------|
| `module_name` | 模块目录名 | `mycompany_tasks` |
| `models` | 主模型列表（至少 1 个） | `task`, `tag` |
| `addons_path` | 输出目录 | `odoo19_custom_addons/` |

**可选参数：** `depends`、`application`、`with_demo`、`with_tests`

**执行步骤（严格顺序）：**

1. 确认 Odoo 19 与 addons 路径
2. 创建 §2.1 标准目录树
3. 写 `__manifest__.py`（version `19.0.1.0.0`，data 顺序：security → views → data）
4. 对每个 model 执行 `@odoo-gen:model`
5. 执行 `@odoo-gen:security`
6. 执行 `@odoo-gen:views`（含 menu/action）
7. 若 `with_tests` → 执行 `@odoo-gen:test`
8. 校验清单（§21 末尾）

---

### `@odoo-gen:model`

**触发示例：** `@odoo-gen:model mycompany.task Task`

**必填参数：** `_name`、`ModelName`、`fields`

**执行步骤：**

1. 读取 `references/templates.md` → Python 模型模板
2. 替换占位符
3. 按 §4–§19 规范排列：字段 → `models.Constraint` 类属性 → compute → constrains → onchange → CRUD → action
4. Many2one 加 `index=True`
5. 更新 `models/__init__.py`
6. **禁止** onchange 承载业务逻辑；**禁止** `_sql_constraints`

---

### `@odoo-gen:views`

**触发示例：** `@odoo-gen:views mycompany.task list,form,kanban,search`

**执行步骤：**

1. 生成 `views/<module>_<model>_views.xml`
2. **List：** `<list>` 标签
3. **Form：** `invisible="state != 'draft'"` 表达式
4. **Kanban：** `<t t-name="card">`
5. **Search：** filter + group_by
6. 生成 `views/<module>_menus.xml`：**先** action，**后** menuitem
7. `view_mode` 使用 `kanban,list,form`

---

### `@odoo-gen:security`

**执行步骤：**

1. 生成 `security/<module>_groups.xml`（Odoo 19：`res.groups.privilege` + `privilege_id`）
2. 生成 `security/ir.model.access.csv`
3. 若需行级隔离 → `security/<module>_security.xml`（ir.rule）
4. 确认每个 `_name` 在 CSV 中有对应 ACL
5. manifest data 中 security 文件排在 views 之前

---

### `@odoo-gen:test`

**执行步骤：**

1. 创建 `tests/test_<model_name>.py`
2. `@tagged("post_install", "-at_install")` + `TransactionCase`
3. `setUpClass` 自建数据，**不依赖 demo**
4. 覆盖：create、核心 `action_*`、constraint 违反、unlink 限制
5. **禁止** `cr.commit()` / `cr.execute()`

**运行：**

```bash
odoo-bin -i <module> --test-enable --test-tags /<module>
```

---

### `@odoo-gen:inherit-model`

**触发示例：** `@odoo-gen:inherit-model res.partner custom_field:Char`

**必填参数：**

| 参数 | 说明 |
|------|------|
| `parent_model` | 被继承模型，如 `res.partner` |
| `fields` | 新增字段列表 |

**执行步骤：**

1. 单独文件 `models/<inherited_snake>.py`
2. `_inherit = "<parent.model>"`，只增字段/方法，不删 core 字段
3. 重写 CRUD 必须 `return super()...`
4. 删除检查优先 `@api.ondelete(at_uninstall=False)`

---

### `@odoo-gen:inherit-view`

**触发示例：** `@odoo-gen:inherit-view base.view_partner_form res.partner custom_field after name`

**必填参数：**

| 参数 | 说明 |
|------|------|
| `parent_view_id` | 原始视图 xml id |
| `model` | 模型 `_name` |
| `field_name` | 新增字段名 |
| `position` | xpath 位置（after/before/inside/replace/attributes） |
| `ref_field` | 参考字段名 |

**执行步骤：**

1. xml id：`<original_id>.inherit.<detail>`
2. xpath position：`inside|replace|before|after|attributes`
3. **禁止**覆盖原生 form/list 根节点

---

### `@odoo-gen:wizard`

**触发示例：** `@odoo-gen:wizard mycompany.task.assign.wizard AssignWizard`

**必填参数：**

| 参数 | 说明 |
|------|------|
| `wizard_model` | TransientModel `_name` |
| `WizardClass` | Python 类名 |

**输出文件清单：**

- `wizard/<wizard_file>.py`（TransientModel + `action_confirm`）
- `wizard/<wizard_file>_views.xml`（form + action）
- manifest 添加 wizard 路径
- security ACL for transient model

---

### `@odoo-gen:report`

**触发示例：** `@odoo-gen:report mycompany.task Task Report`

**必填参数：**

| 参数 | 说明 |
|------|------|
| `model` | 报表绑定的模型 `_name` |
| `report_name` | 报表显示名称 |

**输出文件清单：**

- `report/<module>_reports.xml`（`ir.actions.report` 定义）
- `report/<module>_templates.xml`（QWeb 模板，`t-call="web.external_layout"`）
- manifest 添加 report 路径

---

### `@odoo-gen:fix-odoo19`

**扫描替换规则：**

| 遗留（Odoo ≤16） | Odoo 19 |
|-----------------|---------|
| `<tree>` | `<list>` |
| `view_mode="tree,form"` | `view_mode="list,form"` |
| `view_*_tree` xml id | `view_*_list` |
| `attrs="{'invisible': [...]}"` | `invisible="..."` 表达式 |
| `states="draft"` | `invisible="state != 'draft'"` |
| `t-name="kanban-box"` | `t-name="card"` |
| `_sql_constraints` / `_constraints` 列表 | `models.Constraint(...)` 作为类属性 |
| menu 在 action 之前 | 调换顺序 |

---

### 生成后校验清单

执行任意 `@odoo-gen:*` 命令后，Agent **必须**自检：

- [ ] `version` 以 `19.0.` 开头
- [ ] 每个 `_name` 有 ACL 条目
- [ ] manifest data 顺序：security → views → data
- [ ] XML 中 action 先于 menuitem
- [ ] 无 `<tree>` / `attrs` / `states` / `kanban-box`
- [ ] 无 onchange 业务逻辑
- [ ] 无 `cr.commit()` / 无拼接 SQL
- [ ] 翻译用 `_("...", arg)` 而非先 `%` 再 `_`
- [ ] 测试不依赖 demo 数据

---

## §22 参考链接

- [Tutorials 索引](https://www.odoo.com/documentation/19.0/developer/tutorials.html)
- [Server framework 101](https://www.odoo.com/documentation/19.0/developer/tutorials/server_framework_101.html)
- [Coding guidelines](https://www.odoo.com/documentation/19.0/contributing/development/coding_guidelines.html)
- [ORM API Reference](https://www.odoo.com/documentation/19.0/developer/reference/backend/orm.html)

**本地参考：**

| 资源 | 项目路径 |
|------|---------|
| **小白开发指南** | `docs/ODOO19_小白开发指南.md` |
| **开发工作流（引导）** | `docs/ODOO19_开发工作流.md` |
| **@odoo-gen 命令指南** | `docs/ODOO19_odoo-gen命令指南.md` |
| Skill 主文件 | `.qoder/skills/odoo19-dev-guide/SKILL.md` |
| 代码模板 | `references/templates.md` |
| API 速查 | `references/api_reference.md` |
| 常见错误速查 | `references/common_errors.md` |
| 交付校验清单 | `references/odoo19_checklist.md` |
| VS Code Snippets | `.vscode/odoo19.code-snippets` |
| 人机审核流程 | `.qoder/skills/odoo19-unified-dev/SKILL.md` |
| 自动化脚本 | `.qoder/scripts/` |

---

## §23 Mixins（官方教程：Reuse code with mixins）

- Chatter、活动、附件等能力通过 **mixin 模型**继承获得（如 `mail.thread`）。
- 常用 mixin：
  - `mail.thread`：消息追踪、chatter
  - `mail.activity.mixin`：活动管理
  - `mail.cc.mixin`：抄送功能
  - `portal.mixin`：门户访问
- 使用方式：`_inherit = ['mail.thread']`，或在 `_name` 模型中添加 `_inherit` 列表
- 适用场景：需要消息追踪、活动、序列号等标准功能时，查阅官方 mixin 文档，**不由 Snippets 覆盖**。

---

## §24 Website Theme（官方教程：Build a website theme）

- 涵盖网站页面、SCSS/JS、building blocks、动态模板、翻译与上线。
- 关键文件结构：
  - `static/src/scss/`：SCSS 样式文件
  - `views/templates.xml`：前端页面模板
  - `controllers/`：自定义路由
- 属于前端/网站构建范畴，**超出当前 Snippets 范围**，由 Skill 在完整生成时参考官方教程。
