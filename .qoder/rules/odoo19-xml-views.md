---
description: Odoo 19 XML 视图文件强制规范；编辑 views/*.xml 时自动生效
globs: odoo19_custom_addons/**/views/*.xml,odoo19_custom_addons/**/data/*.xml,odoo19_custom_addons/**/report/*.xml
alwaysApply: false
---

# Odoo 19 XML 视图规范

编辑 XML 视图文件时，必须遵循以下 Odoo 19 强制规则：

## 标签替换（Odoo 19 新）

| 禁止使用 | 必须使用 |
|----------|---------|
| `<tree>` | `<list>` |
| `view_mode="tree,form"` | `view_mode="kanban,list,form"` |
| `view_*_tree` xml id | `view_*_list` xml id |
| `t-name="kanban-box"` | `t-name="card"` |

## 属性表达式（替代 attrs/states）

| 禁止使用 | 必须使用 |
|----------|---------|
| `attrs="{'invisible': [('state','=','done')]}"` | `invisible="state == 'done'"` |
| `attrs="{'readonly': [('state','=','done')]}"` | `readonly="state == 'done'"` |
| `attrs="{'required': [('type','=','service')]}"` | `required="type == 'service'"` |
| `states="draft"` | `invisible="state != 'draft'"` |

## 菜单顺序

- **action** 必须定义在 **menuitem** 之前
- 否则会导致菜单无法加载

## List 视图

- 根元素使用 `<list>` 标签
- 建议添加 `limit="80"` 避免大表全加载
- `<field>` 应作为 `<list>` 的直接子元素，禁止在 `<field>` 内再嵌套其他字段

## Form 视图

- `invisible`/`readonly`/`required` 使用 Python 表达式语法
- Kanban 使用 `<t t-name="card">` 替代 `<t t-name="kanban-box">`
- Search 视图使用 `<search>` 标签

## 继承视图

- xml id 格式：`<original_id>.inherit.<detail>`
- xpath position：`inside|replace|before|after|attributes`
- **禁止**覆盖原生 form/list 根节点

## 外部 ID 规范

- 使用模块前缀：`module.view_model_list`
- 避免使用自动生成的 ID
