---
description: Odoo 19 自定义模块开发规范；编辑 addons 时遵循小白指南与 skill
globs: odoo19_custom_addons/**/*
alwaysApply: false
---

# Odoo 19 开发规则

开发本仓库自定义模块时：

1. **卡住或不知下一步** → 读 `docs/ODOO19_开发工作流.md` 选工作流 1–8
2. **新功能从需求做起** → 读 `docs/ODOO19_模块开发流水线.md` 六阶段 + Gate
3. **高效做法 / AI 能力** → `docs/ODOO19_小白最佳实践.md`、`docs/ODOO19_AI助力总览.md`
4. **先读** `docs/ODOO19_小白开发指南.md` 与 `docs/ODOO19_odoo-gen命令指南.md`；完整规范见 `.qoder/skills/odoo19-dev-guide/SKILL.md`
5. **日常碎片**用 Snippets（`.vscode/odoo19.code-snippets`），**完整生成**用 `@odoo-gen:*` 命令
6. **Odoo 19 强制**：`<list>` 非 `<tree>`；`t-name="card"`；`invisible` 表达式；`models.Constraint`；`res.groups.privilege` + `privilege_id`
7. manifest：`version` 以 `19.0.` 开头；`data` 顺序 security → views → data；action 先于 menuitem
8. 禁止：onchange 业务逻辑、`cr.commit()`、测试依赖 demo、`_sql_constraints`、`_constraints` 列表；SQL 约束用 `models.Constraint(...)` 作为类属性
9. **人机审核**：复杂需求走 `.qoder/skills/odoo19-unified-dev/SKILL.md` 审核流程（7 个检查点）
10. **自动化脚本**：测试/质量/性能检查脚本位于 `.qoder/scripts/`
