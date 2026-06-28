# Odoo 19 网页布局与可视化

> **小白视角：** 后端界面 = 模型字段 + XML 视图 + 动作菜单；浏览器里看到的页面由 Web 客户端渲染。  
> **权威路径：** `/opt/odoo-dev/docs/ODOO19_网页布局与可视化.md`  
> 在 Cursor 聊天框输入 `@ODOO19_网页布局与可视化.md` 可引用全文。

**配套文档：**

- [ODOO19_开发工作流.md](./ODOO19_开发工作流.md) — **工作流 4** 加/改界面
- [ODOO19_小白开发指南.md](./ODOO19_小白开发指南.md) — Snippets、Odoo 19 防错
- [ODOO19_小白最佳实践.md](./ODOO19_小白最佳实践.md) — 小步迭代验证

**本仓库示例：** `odoo19_custom_addons/demo/views/views.xml`

---

## 目录

1. [整体架构：从 XML 到浏览器](#1-整体架构从-xml-到浏览器)
2. [视图类型一览](#2-视图类型一览)
3. [动作与菜单（页面入口）](#3-动作与菜单页面入口)
4. [Form 表单布局](#4-form-表单布局)
5. [List 列表](#5-list-列表)
6. [Kanban 看板](#6-kanban-看板)
7. [Search 搜索栏](#7-search-搜索栏)
8. [图表类可视化](#8-图表类可视化)
9. [常用 Widget（字段展示组件）](#9-常用-widget字段展示组件)
10. [显示/隐藏与行样式](#10-显示隐藏与行样式)
11. [视图继承（改别人的界面）](#11-视图继承改别人的界面)
12. [与 demo 模块对照](#12-与-demo-模块对照)
13. [开发工具速查](#13-开发工具速查)
14. [常见误区](#14-常见误区)

---

## 1. 整体架构：从 XML 到浏览器

```mermaid
flowchart LR
    A[Python 模型<br/>demo.task] --> B[XML 视图 arch<br/>ir.ui.view]
    B --> C[动作 ir.actions.act_window]
    C --> D[菜单 menuitem]
    D --> E[Web 客户端 OWL<br/>渲染页面]
    E --> F[浏览器界面]
```

| 层级 | 你写什么 | 存哪里 | 用户看到什么 |
|------|---------|--------|-------------|
| 数据 | `fields.Char` 等 | `models/*.py` | 字段值 |
| 布局 | `<form>` `<list>` 等 | `views/*.xml` | 排版、按钮、分组 |
| 入口 | `action` + `menuitem` | 同文件或 `*_menus.xml` | 左侧菜单、打开哪个视图 |
| 渲染 | （不用写） | Odoo `web` 模块 | 最终网页 |

**关键：** 模型里有的字段，必须在视图里写 `<field name="..."/>` 才会显示（计算字段同理）。

---

## 2. 视图类型一览

Odoo 19 后端常用视图类型（`ir.ui.view` 的 `type`）：

| 类型 | 根元素 | 用途 | 小白优先级 |
|------|--------|------|-----------|
| **list** | `<list>` | 表格列表、批量浏览 | ⭐⭐⭐ 必学 |
| **form** | `<form>` | 单条记录详情、编辑 | ⭐⭐⭐ 必学 |
| **kanban** | `<kanban>` | 卡片看板、按状态分列 | ⭐⭐ 常用 |
| **search** | `<search>` | 顶部筛选、分组、搜索 | ⭐⭐ 常用 |
| **graph** | `<graph>` | 柱状/折线/饼图 | ⭐ 分析用 |
| **pivot** | `<pivot>` | 数据透视表 | ⭐ 分析用 |
| **calendar** | `<calendar>` | 日历视图 | ⭐ 有日期字段时 |
| **qweb** | QWeb 模板 | 报表 PDF、网站页 | 进阶 |

**Odoo 19 强制：** 用 `<list>`，**不要** `<tree>`；`view_mode="list,form"`，**不要** `tree,form`。

---

## 3. 动作与菜单（页面入口）

用户点菜单 → 触发 `ir.actions.act_window` → 按 `view_mode` 打开对应视图。

```xml
<!-- ① 先定义 action -->
<record id="action_demo_tasks" model="ir.actions.act_window">
    <field name="name">Tasks</field>
    <field name="res_model">demo.task</field>
    <field name="view_mode">kanban,list,form</field>
</record>

<!-- ② 再定义 menuitem -->
<menuitem id="menu_demo_tasks" name="Tasks" parent="menu_demo_root" action="action_demo_tasks"/>
```

| 字段 | 含义 |
|------|------|
| `res_model` | 打开哪个模型 |
| `view_mode` | 可用视图顺序；第一个为默认 |
| `domain` | 过滤记录（可选） |
| `context` | 默认值、搜索默认值（可选） |

**规则：** manifest 的 `data` 里，**action 必须写在 menuitem 之前**。

---

## 4. Form 表单布局

Form 是最常用的「详情页」布局，典型结构：

```
<form>
  <header>          ← 顶部按钮 + 状态条
  <sheet>           ← 主内容区（白底卡片）
    <div class="oe_title">  ← 大标题（可选）
    <group>         ← 两列字段布局
    <notebook>      ← 多页签
      <page>
  <chatter>         ← 消息/关注（mail 模块，可选）
</form>
```

### demo 模块中的 Form 示例

```40:67:odoo19_custom_addons/demo/views/views.xml
            <form string="Task">
                <header>
                    <button name="action_start" string="Start" type="object" class="oe_highlight" invisible="state != 'draft'"/>
                    <button name="action_done" string="Done" type="object" class="oe_highlight" invisible="state != 'in_progress'"/>
                    <button name="action_cancel" string="Cancel" type="object" invisible="state not in ['draft', 'in_progress']"/>
                    <field name="state" widget="statusbar"/>
                </header>
                <sheet>
                    <group>
                        <group>
                            <field name="name"/>
                            <field name="user_id"/>
                        </group>
                        <group>
                            <field name="priority"/>
                            <field name="date_deadline"/>
                        </group>
                    </group>
                    ...
                </sheet>
            </form>
```

### 布局元素说明

| 元素 | 作用 |
|------|------|
| `<header>` | 工作流按钮、`statusbar` 状态条 |
| `<sheet>` | 主表单区域，Odoo 标准白卡片样式 |
| `<group>` | 字段分组；嵌套两个 `<group>` = 左右两列 |
| `<notebook>` + `<page>` | 多标签页（如「描述」「明细行」） |
| `<separator string="..."/>` | 分组标题线 |
| `class="oe_title"` + `<h1>` | 记录名称大字展示 |

### 按钮

```xml
<button name="action_done" string="完成" type="object"
        class="oe_highlight"
        invisible="state != 'draft'"/>
```

| 属性 | 说明 |
|------|------|
| `type="object"` | 调用模型上的 Python 方法 |
| `type="action"` | 打开另一个 action |
| `invisible` | Odoo 19 表达式，**不用** `attrs` / `states` |
| `class="oe_highlight"` | 主按钮蓝色高亮 |

---

## 5. List 列表

表格视图，适合浏览、排序、可选行内编辑。

```xml
<list string="Tasks"
      decoration-danger="is_overdue"
      decoration-muted="state == 'cancelled'">
    <field name="name"/>
    <field name="state"/>
    <field name="priority"/>
    <field name="user_id"/>
    <field name="date_deadline"/>
</list>
```

### 常用 list 属性

| 属性 | 作用 |
|------|------|
| `decoration-danger="条件"` | 满足条件时行文字红色（逾期示例） |
| `decoration-muted="条件"` | 灰色弱化 |
| `decoration-bf="条件"` | 加粗 |
| `decoration-it="条件"` | 斜体 |
| `default_order="name desc"` | 默认排序 |
| `editable="bottom"` | 列表底部行内新建/编辑 |
| `multi_edit="1"` | 多选批量编辑 |

**条件写法：** Python 表达式，字段名直接写，如 `is_overdue`、`state == 'done'`。

---

## 6. Kanban 看板

卡片视图，常按 `state` 等字段分列展示。

```xml
<kanban default_group_by="state">
    <field name="priority"/>
    <field name="user_id"/>
    <templates>
        <t t-name="card">
            <div class="oe_kanban_card">
                <strong><field name="name"/></strong>
                <field name="tag_ids" widget="many2many_tags"/>
                <field name="priority" widget="priority"/>
                <field name="user_id" widget="many2one_avatar"/>
            </div>
        </t>
    </templates>
</kanban>
```

| 要点 | Odoo 19 |
|------|---------|
| 卡片模板名 | `<t t-name="card">` ✅ |
| 旧写法 | `<t t-name="kanban-box">` ❌ |
| `default_group_by` | 默认按哪列分组 |
| `<field>` 在 `<templates>` 外 | 供分组/排序用的字段要声明 |

---

## 7. Search 搜索栏

控制列表/看板上方的搜索、筛选、分组。

```xml
<search string="Tasks">
    <field name="name"/>
    <field name="user_id"/>
    <filter string="我的任务" name="my_tasks" domain="[('user_id', '=', uid)]"/>
    <filter string="已逾期" name="overdue" domain="[('is_overdue', '=', True)]"/>
    <separator/>
    <filter string="状态" name="group_state" context="{'group_by': 'state'}"/>
</search>
```

| 元素 | 作用 |
|------|------|
| `<field>` | 快速搜索框可搜的字段 |
| `<filter domain="...">` | 预设筛选条件 |
| `context="{'group_by': '字段'}"` | 分组依据 |
| `<searchpanel>` | 左侧分类面板（进阶） |

Snippet：`odoo-search-view`

---

## 8. 图表类可视化

在 `view_mode` 中加入 `graph` / `pivot` / `calendar` 即可切换分析视图。

### Graph 柱状/折线图

```xml
<graph string="Tasks by State" type="bar">
    <field name="state"/>
    <field name="id" type="measure"/>
</graph>
```

`type`：`bar` | `line` | `pie`

### Pivot 透视表

```xml
<pivot string="Task Analysis">
    <field name="user_id" type="row"/>
    <field name="state" type="col"/>
    <field name="id" type="measure"/>
</pivot>
```

### Calendar 日历

```xml
<calendar string="Tasks" date_start="date_deadline" color="user_id">
    <field name="name"/>
</calendar>
```

**前提：** 模型有对应的日期字段（如 `date_deadline`）。

---

## 9. 常用 Widget（字段展示组件）

在 `<field>` 上加 `widget="..."` 改变展示方式：

| widget | 适用字段 | 效果 |
|--------|---------|------|
| `statusbar` | Selection | 顶部流程状态条 |
| `priority` | Selection | 星级优先级 |
| `many2many_tags` | Many2many | 彩色标签 |
| `many2one_avatar` | Many2one (user) | 用户头像 |
| `badge` | Selection | 徽章样式 |
| `html` | Html | 富文本 |
| `image` | Binary | 图片预览 |
| `monetary` | Monetary | 货币格式 |
| `progressbar` | Float/Integer | 进度条 |

demo 模块已用：`statusbar`、`many2many_tags`、`priority`、`many2one_avatar`。

---

## 10. 显示/隐藏与行样式

### Odoo 19：用表达式，不用 attrs

| 旧（≤16）❌ | Odoo 19 ✅ |
|------------|-----------|
| `attrs="{'invisible': [('state','!=','draft')]}"` | `invisible="state != 'draft'"` |
| `states="draft"` | `invisible="state != 'draft'"` |

### 常用 invisible 示例

```xml
invisible="state != 'draft'"
invisible="state not in ['draft', 'in_progress']"
invisible="not user_id"
readonly="state == 'done'"
required="state == 'in_progress'"
```

### List 行颜色（decoration）

```xml
<list decoration-danger="is_overdue"
      decoration-success="state == 'done'">
```

装饰名 → Bootstrap 文字色：`danger`红、`success`绿、`warning`黄、`muted`灰、`bf`粗、`it`斜体。

---

## 11. 视图继承（改别人的界面）

不修改 core 代码，用 xpath 插入/替换节点：

```xml
<record id="view_partner_form_inherit_demo" model="ir.ui.view">
    <field name="name">res.partner.form.inherit.demo</field>
    <field name="model">res.partner</field>
    <field name="inherit_id" ref="base.view_partner_form"/>
    <field name="arch" type="xml">
        <xpath expr="//field[@name='phone']" position="after">
            <field name="custom_field"/>
        </xpath>
    </field>
</record>
```

| position | 含义 |
|----------|------|
| `after` / `before` | 在某节点后/前 |
| `inside` | 放入某节点内部 |
| `replace` | 替换某节点 |
| `attributes` | 改某节点属性 |

Agent：`@odoo-gen:inherit-view` · Snippet：`odoo-inherit-view`

---

## 12. 与 demo 模块对照

| 文件区域 | 视图类型 | 学到的布局 |
|---------|---------|-----------|
| `view_demo_task_form` | form | header + sheet + group + notebook |
| `view_demo_task_list` | list | 基础列 |
| `view_demo_task_kanban` | kanban | card 模板 + widget |
| `action_demo_tasks` | action | `kanban,list,form` 多视图切换 |

### 建议练习（工作流 4 + 8）

1. list 加 `decoration-danger="is_overdue"`（模型已有 `is_overdue` 字段）
2. 补 `odoo-search-view`（按状态分组、筛「我的任务」）
3. 可选：加 graph 视图，`view_mode` 改为 `kanban,list,form,graph`
4. 每次改完：`-u demo` → 浏览器刷新

---

## 13. 开发工具速查

| 你想做 | 工具 |
|--------|------|
| 新建 list/form/kanban | Snippets：`odoo-list-view`、`odoo-form-view`、`odoo-kanban-view` |
| 整块视图 + 菜单 | Agent：`@odoo-gen:views demo.task list,form,kanban,search` |
| 继承 core 视图 | Agent：`@odoo-gen:inherit-view` |
| 不知道改哪 | [工作流 4](./ODOO19_开发工作流.md#工作流-4加--改界面视图菜单) |
| 改完验证 | `-u demo` + 浏览器 |

---

## 14. 常见误区

| 误区 | 正确 |
|------|------|
| 用了 `<tree>` | 用 `<list>` |
| `view_mode="tree,form"` | `view_mode="list,form"` |
| 加了字段但界面没有 | 视图里补 `<field>`，并 `-u` |
| kanban 用 `kanban-box` | 用 `t-name="card"` |
| 按钮用 `attrs` 控制显示 | 用 `invisible="表达式"` |
| menu 写在 action 前面 | **先 action，后 menuitem** |
| 只改 XML 不升级 | 必须 `-u 模块名` |

---

## 延伸阅读

- [Odoo 19 官方教程 · Define module data](https://www.odoo.com/documentation/19.0/developer/tutorials/server_framework_101/06_basicviews.html)
- [Odoo 19 官方 · Views](https://www.odoo.com/documentation/19.0/developer/reference/user_interface/view_architectures.html)
- 网站前台 / QWeb 页面 → 进阶主题（`website` 模块），本指南侧重**后端业务界面**

---

*与 Snippets、工作流文档同步维护。*
