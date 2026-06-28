# Odoo 19 常见错误速查表

> AI 排查错误时优先查此表，快速定位根因。

---

## XML 视图错误

### `Unknown field 'tree' in view`

**原因：** Odoo 19 已移除 `<tree>` 标签支持。
**修复：** 将 `<tree>` 替换为 `<list>`，同时更新 `view_mode="list,form"`。

### `AttributeError: attrs`

**原因：** Odoo 19 不再支持 `attrs` 属性。
**修复：**
```xml
<!-- 错误 -->
<field name="x" attrs="{'invisible': [('state','=','done')]}"/>
<!-- 正确 -->
<field name="x" invisible="state == 'done'"/>
```

### `Menu cannot be loaded, action not found`

**原因：** menuitem 定义在 action 之前，导致加载时 action 尚未注册。
**修复：** 确保 manifest `data` 列表中 action 文件在 menu 文件之前，或在同一文件中 action record 在 menuitem 之前。

### `QWeb template not found: kanban-box`

**原因：** Odoo 19 Kanban 使用 `t-name="card"` 替代 `t-name="kanban-box"`。
**修复：** 替换 `<t t-name="kanban-box">` 为 `<t t-name="card">`。

---

## 模型/ORM 错误

### `TypeError: _sql_constraints is not supported`

**原因：** Odoo 19 废弃 `_sql_constraints` 属性（同时 `_constraints` 列表也已废弃）。
**修复：** 将 `models.Constraint` 直接定义为**类属性**（非列表）：
```python
# 错误（Odoo ≤16）
_sql_constraints = [('name_unique', 'UNIQUE(name)', 'Name must be unique.')]

# 错误（Odoo 19 已废弃）
_constraints = [models.Constraint('UNIQUE(name)', 'Name must be unique.')]

# 正确（Odoo 19）
class MyModel(models.Model):
    _name = 'my.model'

    _name_uniq = models.Constraint(
        'UNIQUE(name)',
        'Name must be unique.',
    )
    _check_positive = models.Constraint(
        'CHECK(amount > 0)',
        'Amount must be positive.',
    )
```
**注意：** 每个约束是独立的类属性（如 `_name_uniq`、`_check_positive`），**不是**放在列表中。

### `res.groups.category_id is deprecated`

**原因：** Odoo 19 使用 `res.groups.privilege` + `privilege_id` 替代 `category_id`。
**修复：**
```xml
<!-- 错误 -->
<record id="module_category_tasks" model="ir.module.category">
<!-- 正确 -->
<record id="module_privilege_tasks" model="res.groups.privilege">
    <field name="name">Tasks</field>
</record>
```

### `Field compute method error`

**原因：** 计算字段缺少 `@api.depends` 装饰器，或依赖字段名拼写错误。
**排查：** 检查 `@api.depends('field_name')` 中的字段名是否与模型定义一致。

### `onchange not working`

**原因：** Odoo 19 中 onchange 仅作为 UI 辅助，不承载业务逻辑。
**修复：** 将业务逻辑移至 `@api.constrains` 或 `compute` 方法。

---

## 安全错误

### `Access Error: Missing access rights`

**原因：** 模型缺少 ACL 配置。
**修复：** 在 `security/ir.model.access.csv` 中为每个模型添加至少一条 ACL。

### `Record rule domain error`

**原因：** `domain_force` 中的字段名不存在或格式错误。
**排查：**
```xml
<!-- 错误 -->
<field name="domain_force">[('user_id','=',user)]</field>
<!-- 正确 -->
<field name="domain_force">[('user_id','=',user.id)]</field>
```

---

## 测试错误

### `TransactionManagementError: current transaction is aborted`

**原因：** 测试中调用了 `cr.commit()`，破坏了事务隔离。
**修复：** 移除所有 `cr.commit()` 调用。

### `AssertionError: demo data not found`

**原因：** 测试依赖 demo 数据，但 demo 数据未安装。
**修复：** 在 `setUpClass` 中创建独立测试数据。

### `Test fails intermittently`

**原因：** 测试间共享可变状态，或依赖其他测试的副作用。
**修复：** 每条测试使用 `setUpClass` 创建独立数据，避免全局状态。

---

## 性能错误

### `N+1 query problem`

**原因：** 循环内调用 `search()` 或 `read()`。
**修复：**
```python
# 错误
for record in records:
    related = self.env['other.model'].search([('id', '=', record.other_id.id)])
# 正确
related_map = {r.id: r for r in records.mapped('other_id')}
```

### `Search limit exceeded`

**原因：** List 视图未设置 `limit`，默认加载所有记录。
**修复：** 在视图 XML 中添加 `limit="80"`。

### `Many2one without index`

**原因：** 高频 JOIN 的 Many2one 字段缺少 `index=True`。
**修复：** 为频繁用于过滤/排序的 Many2one 字段添加 `index=True`。

---

## manifest 错误

### `Module not found after update`

**原因：** `version` 未以 `19.0.` 开头，或 `__manifest__.py` 语法错误。
**排查：** 检查 manifest 文件语法、version 格式、`data` 列表文件路径是否正确。

### `Data file not found: security/xxx.csv`

**原因：** manifest `data` 中引用的文件路径错误。
**排查：** 确认文件存在且路径与 manifest 中声明一致。
