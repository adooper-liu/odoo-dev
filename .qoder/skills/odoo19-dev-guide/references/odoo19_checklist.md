# Odoo 19 模块交付校验清单

> 每次交付模块前，AI 必须逐项核对此清单。
> 此文件为独立参考，供 Skill 和 Rule 引用。

---

## 1. 模块结构

- [ ] 目录结构符合 §2.1 标准（models/ views/ security/ tests/ data/）
- [ ] 文件名仅 `[a-z0-9_]`，目录权限 `755`，文件权限 `644`
- [ ] `static/description/icon.png` 存在（128×128 PNG）
- [ ] 根 `__init__.py` 仅 import 子包，不 import `tests`
- [ ] 无禁止文件（models.py / api.py / fields.py 在模块根目录）

## 2. `__manifest__.py`

- [ ] `version` 以 `19.0.` 开头
- [ ] `category` 字段已设置
- [ ] `depends` 列表完整
- [ ] `data` 顺序：security → views/menus → data → report → wizard
- [ ] `demo` 键独立，业务代码不依赖 demo 数据

## 3. 模型（Python）

- [ ] 字段顺序：私有属性 → 字段 → Constraint → compute → constrains → onchange → CRUD → action
- [ ] Many2one 高频字段有 `index=True`
- [ ] `onchange` 仅做 UI 辅助，无业务逻辑
- [ ] SQL 约束使用 `models.Constraint(...)` 作为类属性（非列表），无 `_sql_constraints` 或 `_constraints`
- [ ] 删除检查使用 `@api.ondelete(at_uninstall=False)`
- [ ] 计算字段有 `@api.depends`，必要时 `store=True`
- [ ] 重写 CRUD 方法时 `return super()...`
- [ ] 无 `cr.commit()` / 无拼接 SQL

## 4. XML 视图

- [ ] 使用 `<list>` 标签（非 `<tree>`）
- [ ] `view_mode` 包含 `list`（非 `tree`）
- [ ] Kanban 使用 `t-name="card"`（非 `kanban-box`）
- [ ] 使用 `invisible`/`readonly`/`required` 表达式（非 `attrs`/`states`）
- [ ] action record 定义在 menuitem 之前
- [ ] List 视图建议有 `limit="80"`
- [ ] 继承视图 xml id 格式 `<original>.inherit.<detail>`
- [ ] 继承视图**未**覆盖原生 form/list 根节点
- [ ] 所有标签正确闭合，缩进一致

## 5. 安全配置

- [ ] 每个 `_name` 在 `ir.model.access.csv` 中至少一条 ACL
- [ ] 使用 `res.groups.privilege` + `privilege_id`（非 `category_id`）
- [ ] 记录规则 `domain_force` 字段名正确
- [ ] 敏感字段有 `groups` 限制
- [ ] 无硬编码 ID（使用 xml_id）

## 6. 测试

- [ ] 使用 `TransactionCase` + `@tagged("post_install", "-at_install")`
- [ ] `setUpClass` 自建数据，不依赖 demo
- [ ] 无 `cr.commit()` / `cr.execute()`
- [ ] 覆盖：create、核心 action、constraint、unlink、compute
- [ ] 测试可独立运行，不依赖其他测试的状态

## 7. 国际化

- [ ] 翻译使用 `_("...", arg)` 而非先 `%` 再 `_`
- [ ] 用户可见字符串已标记为可翻译

## 8. 性能

- [ ] 循环内无 `search()` / `write()`
- [ ] 计算字段 `store=True`（如频繁访问）
- [ ] 高频查询字段有索引
- [ ] 无大表全加载风险

## 9. 部署验证

- [ ] 模块可正常安装（`-i <module>`）
- [ ] 模块可正常升级（`-u <module>`）
- [ ] 无 Python import 错误
- [ ] 无 XML 解析错误
- [ ] 菜单和视图正常显示
- [ ] 测试全部通过（`--test-enable --test-tags /<module>`）
