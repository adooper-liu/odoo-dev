---
description: Odoo 19 测试文件强制规范；编辑 test_*.py 时自动生效
globs: odoo19_custom_addons/**/tests/test_*.py
alwaysApply: false
---

# Odoo 19 测试文件规范

编辑测试文件时，必须遵循以下强制规则：

## 测试类结构

```python
from odoo.tests import TransactionCase, tagged

@tagged("post_install", "-at_install")
class TestMyModel(TransactionCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        # 自建测试数据，禁止依赖 demo
        cls.record = cls.env["my.model"].create({...})
```

## 禁止事项

| 禁止 | 原因 | 正确做法 |
|------|------|---------|
| `cr.commit()` | 破坏测试事务隔离 | Odoo 自动管理事务 |
| `cr.execute()` | 绕过 ORM 安全层 | 使用 ORM 方法 |
| 依赖 demo 数据 | demo 可能未加载 | `setUpClass` 自建数据 |
| `setUp` 替代 `setUpClass` | 每条测试都重建数据 | 使用 `@classmethod setUpClass` |
| 测试间共享可变状态 | 测试顺序影响结果 | 每条测试独立创建数据 |

## 测试覆盖要求

每个模型至少覆盖：

1. **create** — 正常创建 + 必填字段验证
2. **核心 action** — `action_confirm()`、`action_done()` 等状态流转
3. **constraint** — `ValidationError` 触发测试
4. **unlink** — 删除限制测试（如 `@api.ondelete`）
5. **compute** — 计算字段正确性

## 运行测试

```bash
# 安装并测试
odoo-bin -i <module> --test-enable --test-tags /<module>

# 仅运行测试（不安装）
odoo-bin --test-tags /<module> -d <db>

# 使用脚本
python /opt/odoo-dev/.qoder/scripts/test-runner.sh <module_name> <db_name>
```

## 断言规范

- 使用 `self.assertEqual()`、`self.assertTrue()`、`self.assertRaises()`
- 避免使用 `self.assertFalse(record)` — 应明确检查 `record.exists()`
- 测试约束违反时使用 `with self.assertRaises(ValidationError):`
