# Odoo 19 小白开发工作流

不知道写什么？     →  ODOO19_开发工作流.md     ← 【编码入口】

从需求到交付？     →  ODOO19_模块开发流水线.md  ← 【项目流水线】

需要查命令/工具？  →  ODOO19_小白开发指南.md

需要 @odoo-gen？   →  ODOO19_odoo-gen命令指南.md

> **不知道下一步写什么时，打开本文，按流程走。**  
> **权威路径（请以此为准）：** `/opt/odoo-dev/docs/ODOO19_开发工作流.md`  
> WorkBuddy 导出副本可能过时，勿用其中的 `odoo-model-file`、`odoo-field-text` 等不存在的触发词。  
> 引用：Agent 聊天框 `@ODOO19_开发工作流.md` 或 `@docs/ODOO19_开发工作流.md`

**配套文档：**
- [ODOO19_模块开发流水线.md](./ODOO19_模块开发流水线.md) — 需求→方案→选型→开发→测试→交付，可多模块并行
- [ODOO19_小白最佳实践.md](./ODOO19_小白最佳实践.md) — 四要素口诀、日常节奏、避坑
- [ODOO19_AI助力总览.md](./ODOO19_AI助力总览.md) — AI 四层能力、话术索引
- [ODOO19_网页布局与可视化.md](./ODOO19_网页布局与可视化.md) — form/list/kanban、widget、图表
- [ODOO19_小白开发指南.md](./ODOO19_小白开发指南.md) — 工具说明、防错表
- [ODOO19_odoo-gen命令指南.md](./ODOO19_odoo-gen命令指南.md) — Agent 可复制命令

---

## 0. 先判断：我要做什么？

```mermaid
flowchart TD
    A[我要开发什么？] --> B{从零建新模块？}
    B -->|是| W1[工作流 1：新建模块]
    B -->|否| C{在已有模块加新模型？}
    C -->|是| W2[工作流 2：加新模型]
    C -->|否| D{只加字段/改逻辑？}
    D -->|是| W3[工作流 3：改模型]
    D -->|否| E{加/改界面？}
    E -->|是| W4[工作流 4：加视图菜单]
    E -->|否| F{配权限？}
    F -->|是| W5[工作流 5：配安全]
    F -->|否| G{写测试？}
    G -->|是| W6[工作流 6：写测试]
    G -->|否| H{报错了？}
    H -->|是| W7[工作流 7：排错]
    H -->|否| I[工作流 8：日常迭代]
```

| 你的目标 | 走哪条工作流 |
|---------|-------------|
| 全新业务模块（从没目录开始） | **工作流 1** |
| 模块里多加一张表（如新 model） | **工作流 2** |
| 给现有表加字段、计算方法、按钮逻辑 | **工作流 3** |
| 加 list/form/菜单，或改界面 | **工作流 4** |
| 谁能看、谁能改、谁能删 | **工作流 5** |
| 写单元测试 | **工作流 6** |
| 安装/升级报错、界面不显示 | **工作流 7** |
| 改一点 → 升级 → 看效果（日常） | **工作流 8** |

---

## 通用原则（每条工作流都适用）

| 步骤类型 | 用什么 | 在哪里 |
|---------|--------|--------|
| 写代码骨架 | **Snippets** | 编辑器，`Ctrl+Space` 选「Odoo 19 …」 |
| 整块生成 / 不会写 | **Agent** `@odoo-gen:*` | 聊天框 |
| 不知道写得对不对 | **Agent 审查** | 聊天框 |
| 让代码生效 | **终端** `-i` 或 `-u` | 终端 |
| 看浏览器效果 | **Odoo 界面** | 刷新 + 必要时清缓存 |

**不要：** 在编辑器里等灰色 AI 续写当 Snippet；不要在代码文件里写 `@odoo-gen`。

---

## 工作流 1：新建模块（从零开始）

> 适用：还没有 `odoo19_custom_addons/xxx/` 目录。

### 步骤

| 步 | 做什么 | 工具 | 具体操作 |
|----|--------|------|---------|
| 1 | 想清楚模块名、有哪些模型、字段 | 自己 / Agent 讨论 | 写下来：`模块名`、`模型列表`、`depends` |
| 2 | 生成完整骨架 | Agent | 复制 [odoo-gen 专册 §3](./ODOO19_odoo-gen命令指南.md#3-odoo-genmodule-完整模块) 的 `@odoo-gen:module` 模板，改参数后发送 |
| 3 | 检查生成的文件 | 自己 | 看 `__manifest__.py`、`models/`、`security/`、`views/` 是否齐全 |
| 4 | 安装模块 | 终端 | `./odoo/odoo-bin -c odoo19-dev.conf -d odoo -i <模块名>` |
| 5 | 浏览器验证 | 浏览器 | 菜单是否出现？能否新建记录？ |
| 6 | 规范审查 | Agent | 发：「审查 `odoo19_custom_addons/<模块名>` 按 §14 校验清单」 |
| 7 | 有问题就修 | Agent / Snippets | `@odoo-gen:fix-odoo19` 或手动改 |
| 8 | 升级 + 测试 | 终端 | `-u <模块名>`；可选 `--test-enable` |

### 完成标志

- [ ] 模块能 `-i` 安装无报错
- [ ] 菜单能打开，能 CRUD
- [ ] 每个模型有 ACL
- [ ] 审查清单全绿

---

## 工作流 2：在已有模块里加新模型

> 适用：已有 `demo` 这类模块，要加 `demo.project` 等新表。  
> 参考模块：`odoo19_custom_addons/demo/`

### 步骤

| 步 | 做什么 | 工具 | 具体操作 |
|----|--------|------|---------|
| 1 | 定义模型名和字段 | 自己 | `_name`、字段列表、与谁关联 |
| 2 | 生成模型文件 | Agent 或 Snippets | **不会写** → Agent 发 `@odoo-gen:model`（见专册 §4）<br>**会一点** → 新建 `.py`，输入 `odoo-model-class`，Tab 展开 |
| 3 | 注册模型 | 手动 | `models/__init__.py` 加 `from . import <文件名>` |
| 4 | 加 ACL | Agent 或 Snippets | `@odoo-gen:security` 补充新模型行；或 CSV 加两行 user/manager |
| 5 | 加视图和菜单 | Agent 或 Snippets | `@odoo-gen:views`；或 `odoo-list-view` + `odoo-form-view` + `odoo-menu` |
| 6 | 更新 manifest | 手动 | `data` 里确保 views/security 文件已列入 |
| 7 | 升级 | 终端 | `-u <模块名>` |
| 8 | 验证 + 审查 | 浏览器 + Agent | 新菜单、新建记录、审查 |

### Agent 一键模板

```text
@odoo-gen:model

_name：demo.project
ModelName：DemoProject
模块：demo
字段：name(Char,必填), description(Text), state(Selection draft/done), user_id(Many2one res.users)
输出：odoo19_custom_addons/demo/models/demo_project.py

然后 @odoo-gen:views demo.project list,form,search
并更新 security 与 manifest。
```

---

## 工作流 3：改模型（加字段 / 计算 / 按钮 / 约束）

> 适用：模型已有，要加业务逻辑。当前示例：`demo/models/demo_task.py`

### 3A 加普通字段

| 步 | 操作 |
|----|------|
| 1 | 打开 `models/xxx.py` |
| 2 | 在 `# ===== Fields =====` 区输入 `odoo-field-char` / `odoo-field-m2o` 等，Tab 展开 |
| 3 | 若要在界面显示 → 走 **工作流 4** 在视图加 `<field>` |
| 4 | 终端 `-u <模块名>` |

### 3B 加计算字段

| 步 | 操作 |
|----|------|
| 1 | 在模型类中 `odoo-compute`，Tab 展开 |
| 2 | 填 `@api.depends` 依赖字段 |
| 3 | `for record in self` 里写计算逻辑 |
| 4 | 若 list 要显示 → `store=True` |
| 5 | 视图加字段 → `-u` |

**不会写逻辑时，Agent：**

```text
在 demo.task 模型加计算字段 is_overdue：
依赖 date_deadline 和 state，
date_deadline 早于今天且 state 不是 done/cancelled 时为 True。
store=True，并更新 list 视图。
```

### 3C 加按钮方法（action_*）

| 步 | 操作 |
|----|------|
| 1 | `odoo-action`，Tab 展开 |
| 2 | 方法名 `action_动词`，开头 `self.ensure_one()` |
| 3 | 在 form 视图 header 加 `<button name="action_xxx" type="object" ...>` |
| 4 | 用 `invisible="state != 'draft'"` 控制显示 |
| 5 | `-u` 后点按钮测试 |

### 3D 加约束（数据合法性）

| 步 | 操作 |
|----|------|
| 1 | 简单规则 → `odoo-sql-constraint`（`models.Constraint`） |
| 2 | 复杂规则 → `odoo-constraint`（`@api.constrains`） |
| 3 | 浮点比较用 `float_compare`，Agent 审查时检查 |
| 4 | `-u` 后故意输错数据测约束 |

### 3E 删除前检查

| 步 | 操作 |
|----|------|
| 1 | `odoo-ondelete`，Tab 展开 |
| 2 | **不要**直接重写 `unlink`（除非很清楚） |

---

## 工作流 4：加 / 改界面（视图、菜单）

### 4A 新建完整视图文件

| 步 | 操作 |
|----|------|
| 1 | 新建或打开 `views/xxx_views.xml` |
| 2 | 依次 Snippets：`odoo-list-view` → `odoo-form-view` → 可选 `odoo-kanban-view`、`odoo-search-view` |
| 3 | `odoo-menu` 生成 action + menu（**action 必须在 menu 前**） |
| 4 | manifest `data` 加入该 xml |
| 5 | `-u` → 浏览器刷新 |

### 4B 只在已有视图里加一个字段

| 步 | 操作 |
|----|------|
| 1 | 打开 `views/xxx.xml` |
| 2 | 找到 `<field name="name"/>` 附近，加 `<field name="新字段"/>` |
| 3 | `-u`（可加 `--dev=xml` 启动省重启） |

### 4C 继承别人（或 core）的视图

| 步 | 操作 |
|----|------|
| 1 | Agent：`@odoo-gen:inherit-view`（专册 §9） |
| 2 | 或 Snippet：`odoo-inherit-view` |
| 3 | `-u` 验证 |

---

## 工作流 5：配安全（谁能干什么）

> 适用：新模型没有权限、要分 Agent/Manager、要行级隔离。

### 步骤

| 步 | 做什么 | 工具 |
|----|--------|------|
| 1 | 确定角色：user / manager | 自己 |
| 2 | 生成 privilege + groups + ACL | Agent `@odoo-gen:security` |
| 3 | 需要「只能看自己的」→ 加 ir.rule | Agent 或 `odoo-rule` |
| 4 | manifest 里 security **排在 views 前面** | 手动检查 |
| 5 | `-u` 后用不同用户登录测 | 浏览器 |

### demo 模块示例命令

```text
@odoo-gen:security demo task

模型：demo.task, demo.tag
category：Demo/Tasks
user：CRU 不可删；manager：CRUD
rule：task 仅 user_id = 当前用户 或 为空
```

---

## 工作流 6：写测试

| 步 | 操作 |
|----|------|
| 1 | Agent `@odoo-gen:test <module.model>` 或 Snippet `odoo-test` |
| 2 | `tests/__init__.py` 加 `from . import test_xxx` |
| 3 | `setUpClass` 自建数据，**不用 demo** |
| 4 | 测：create、action、constraint 违反 |
| 5 | 运行：`odoo-bin ... -u <模块> --test-enable --test-tags /<模块>` |

---

## 工作流 7：排错（报错了怎么办）

### 7.1 按错误类型对号入座

| 错误关键词 | 可能原因 | 处理 |
|-----------|---------|------|
| `无效的视图类型 tree` | 用了 `<tree>` | `@odoo-gen:fix-odoo19` 或改 `<list>` |
| `Missing 'card' template` | Kanban 模板名错 | 改 `t-name="card"` |
| `External ID not found` | action/view 引用顺序错 | action 写在 menu 前；检查 xml id |
| `Access Error` | 缺 ACL 或 rule 太严 | 工作流 5；检查 CSV |
| `字段 xxx 不存在` | 视图有字段但模型没定义 | 工作流 3A 补字段 |
| 改了代码没效果 | 没升级模块 | `-u <模块名>` |
| 菜单不显示 | 无 ACL 或 action 错 | 检查 security + menu xml |

### 7.2 排错固定步骤

```text
1. 复制完整报错贴给 Agent
2. Agent：@odoo-gen:fix-odoo19 扫描 <模块路径>
3. -u <模块名>
4. 仍失败 → Agent 审查该文件 + 相关 manifest/security
```

---

## 工作流 8：日常迭代（最常用）

> **改 → 升级 → 看 → 不对再改**，循环此流程。

```
┌─────────────────────────────────────────┐
│  1. 明确本次只改一件事（一个字段/一个按钮） │
└─────────────────┬───────────────────────┘
                  ▼
┌─────────────────────────────────────────┐
│  2. Snippets 写碎片 / Agent 生成整块      │
└─────────────────┬───────────────────────┘
                  ▼
┌─────────────────────────────────────────┐
│  3. 终端：-u <模块名>                     │
└─────────────────┬───────────────────────┘
                  ▼
┌─────────────────────────────────────────┐
│  4. 浏览器刷新，操作验证                  │
└─────────────────┬───────────────────────┘
                  ▼
         ┌────────┴────────┐
         │  OK？           │
         └────────┬────────┘
              否 │      是 │
                 ▼          ▼
         工作流 7 排错    提交代码 / 下一需求
```

### 每日开发检查表（贴在显示器旁）

- [ ] 工作区打开的是 `/opt/odoo-dev`
- [ ] 改完 Python/XML 后执行了 `-u`
- [ ] 新模型加了 ACL
- [ ] 新字段在视图里加了 `<field>`
- [ ] 没用 `<tree>` / `attrs` / `kanban-box`
- [ ] 大改后让 Agent 审查一次

---

## 场景速查：我不知道怎么写 X

### 按目标选工作流 + 工具

| 我想写… | 工作流 | Snippet（编辑器） | Agent（聊天框） |
|--------|--------|------------------|----------------|
| 新模块（从零） | 1 | `odoo-manifest` + `odoo-model` | `@odoo-gen:module` |
| 新模型类 | 2 | `odoo-model-class` | `@odoo-gen:model` |
| 完整模型文件 | 1/2 | `odoo-model` | `@odoo-gen:model` |
| Char 字段 | 3A | `odoo-field-char` | — |
| Many2one | 3A | `odoo-field-m2o` | — |
| One2many | 3A | `odoo-field-o2m` | — |
| Many2many | 3A | `odoo-field-m2m` | — |
| 计算字段 | 3B | `odoo-compute` | 描述公式 |
| 可写计算 inverse | 3B | `odoo-inverse` | — |
| 按钮方法 | 3C | `odoo-action` | — |
| Python 约束 | 3D | `odoo-constraint` | — |
| SQL 约束 | 3D | `odoo-sql-constraint` | — |
| Onchange（仅 UI） | 3 | `odoo-onchange` | — |
| 删除前检查 | 3E | `odoo-ondelete` | — |
| CRUD 重写 | 3 | `odoo-create` / `odoo-write` | — |
| List 视图 | 4A | `odoo-list-view` | `@odoo-gen:views` |
| Form 视图 | 4A | `odoo-form-view` | `@odoo-gen:views` |
| Kanban 视图 | 4A | `odoo-kanban-view` | `@odoo-gen:views` |
| Search 视图 | 4A | `odoo-search-view` | `@odoo-gen:views` |
| 菜单 + Action | 4A | `odoo-menu` | `@odoo-gen:views` |
| 视图继承 | 4C | `odoo-inherit-view` | `@odoo-gen:inherit-view` |
| 模型继承 | — | `odoo-inherit` | `@odoo-gen:inherit-model` |
| 用户组 privilege | 5 | `odoo-groups` | `@odoo-gen:security` |
| ACL CSV | 5 | `odoo-acl` | `@odoo-gen:security` |
| 记录规则 | 5 | `odoo-rule` | `@odoo-gen:security` |
| 单元测试 | 6 | `odoo-test` | `@odoo-gen:test` |
| 向导 | — | `odoo-wizard` | `@odoo-gen:wizard` |
| HTTP 控制器 | — | `odoo-controller` | — |
| PDF 报表 | — | `odoo-report` | `@odoo-gen:report` |
| XML 数据 | — | `odoo-data-record` | — |
| 修 Odoo 16 语法 | 7 | — | `@odoo-gen:fix-odoo19` |

> **注意：** 无独立 Snippet 的字段类型（Text、Integer、Float 等）在编辑器手写，或让 Agent 生成。

### 纯 Snippets 快速建模块（不用 Agent 时）

适合工作流 1，全程在编辑器完成：

| 步 | 新建文件 | 输入触发词 |
|----|---------|-----------|
| 1 | `__manifest__.py` | `odoo-manifest` |
| 2 | `models/xxx.py` | `odoo-model` 或 `odoo-model-class` |
| 3 | `views/xxx_views.xml` | `odoo-list-view` → `odoo-form-view` |
| 4 | `views/xxx_menus.xml` | `odoo-menu` |
| 5 | `security/ir.model.access.csv` | `odoo-acl` |
| 6 | `security/xxx_groups.xml` | `odoo-groups` |
| 7 | 终端 | `-i <模块名>` |

---

## 卡住时问 Agent 的万能句式

```text
我想在 demo 模块实现：<用一句话描述需求>。
请按 docs/ODOO19_开发工作流.md 告诉我应走哪条工作流、
分几步、每步用 Snippet 还是 @odoo-gen，并直接帮我生成代码。
```

示例：

```text
我想在 demo 模块实现：任务逾期时 list 行显示红色，且只有负责人能编辑。
请按 ODOO19_开发工作流.md 引导我完成。
```

---

## 与 demo 模块对照学习

当前 `demo` 模块可作为参照：

| 文件 | 对应工作流 |
|------|-----------|
| `models/demo_task.py` | 工作流 3（模型+compute+action） |
| `views/views.xml` | 工作流 4（list/form/kanban/menu） |
| `security/ir.model.access.csv` | 工作流 5（仅 ACL，缺 groups/rule 可补） |
| `__manifest__.py` | 工作流 1 的 manifest |
| `data/demo_data.xml` | 主数据（master data） |

**建议练习：** 按工作流 5 给 `demo` 补全 security，按工作流 6 加 `test_demo_task.py`。

---

*与 Snippets、Skill、四份指南同步维护。*
