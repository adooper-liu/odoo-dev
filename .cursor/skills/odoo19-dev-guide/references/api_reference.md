# Odoo 19 API Reference

## 字段类型

| 字段类型 | 说明 | 示例 |
|---|---|---|
| `fields.Char` | 字符串 | `name = fields.Char(string='Name', required=True)` |
| `fields.Text` | 长文本 | `description = fields.Text(string='Description')` |
| `fields.Selection` | 选择字段 | `state = fields.Selection([('draft','Draft')], default='draft')` |
| `fields.Many2one` | 多对一 | `user_id = fields.Many2one('res.users', string='User')` |
| `fields.One2many` | 一对多 | `line_ids = fields.One2many('model.line', 'task_id', string='Lines')` |
| `fields.Many2many` | 多对多 | `tag_ids = fields.Many2many('demo.tag', string='Tags')` |
| `fields.Date` | 日期 | `date_deadline = fields.Date(string='Deadline')` |
| `fields.Datetime` | 日期时间 | `create_date = fields.Datetime(string='Created on')` |
| `fields.Integer` | 整数 | `priority = fields.Integer(string='Priority')` |
| `fields.Float` | 浮点数 | `price = fields.Float(string='Price')` |
| `fields.Boolean` | 布尔值 | `is_active = fields.Boolean(string='Active', default=True)` |

## 视图类型

| 视图类型 | XML 标签 | 说明 |
|---|---|---|
| List | `<list>` | 列表视图（Odoo 19 替代 tree） |
| Form | `<form>` | 表单视图 |
| Kanban | `<kanban>` | 看板视图 |
| Calendar | `<calendar>` | 日历视图 |
| Graph | `<graph>` | 图表视图 |
| Pivot | `<pivot>` | 透视表视图 |
| Search | `<search>` | 搜索视图 |

## 常用模型方法

| 方法 | 说明 | 示例 |
|---|---|---|
| `create()` | 创建记录 | `self.create({'name': 'New Task'})` |
| `write()` | 更新记录 | `self.write({'state': 'done'})` |
| `unlink()` | 删除记录 | `self.unlink()` |
| `search()` | 搜索记录 | `self.search([('state','=','draft')])` |
| `search_read()` | 搜索并返回数据 | `self.search_read([], ['name','state'])` |
| `read_group()` | 分组聚合 | `self.read_group([], ['state'], ['state'])` |
| `browse()` | 根据 ID 获取记录 | `self.browse(record_id)` |

## 装饰器

| 装饰器 | 说明 | 示例 |
|---|---|---|
| `@api.depends()` | 定义 compute 字段的依赖 | `@api.depends('date_deadline')` |
| `@api.onchange()` | 字段值变化触发 | `@api.onchange('partner_id')` |
| `@api.constrains()` | 约束检查 | `@api.constrains('price')` |
| `@api.model()` | 类方法装饰器 | `@api.model` |
| `@api.ondelete()` | 删除前检查 | `@api.ondelete(at_uninstall=False)` |
