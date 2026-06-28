---
name: odoo19-unified-dev
description: >
  Odoo 19 统一开发协作系统 - 融合人机审核机制与自动化模板生成。
  整合 Phase 1-3 工具与 odoo19-dev-guide 规范。
  触发词：创建 Odoo 模块、Odoo 19 开发、@odoo-gen、Odoo 错误排查、Odoo 安全配置。
  此技能应在所有 Odoo 19 开发请求时使用。
---

# Odoo 19 统一开发协作系统

> **核心特性：**
> - 7大人工审核检查点（确保质量）
> - 14个模板生成命令（自动化代码生成）
> - 10个自动化脚本（测试/性能/质量/文档）
> - 智能分流机制（简单需求→Snippets；复杂需求→审核流程）

---

## 规范体系

| 文件 | 用途 |
|------|------|
| `.qoder/skills/odoo19-unified-dev/SKILL.md` | 人机审核流程 + 自动化脚本 |
| `.qoder/skills/odoo19-dev-guide/SKILL.md` | 代码规范 §1-§24 + Snippets |

---

## 快速导航（卡住时必读）

1. **卡住或不知下一步** → [ODOO19_开发工作流.md](file:///opt/odoo-dev/docs/ODOO19_开发工作流.md)
2. **新功能从需求做起** → [ODOO19_模块开发流水线.md](file:///opt/odoo-dev/docs/ODOO19_模块开发流水线.md)
3. **高效做法/AI能力** → [ODOO19_小白最佳实践.md](file:///opt/odoo-dev/docs/ODOO19_小白最佳实践.md)
4. **日常碎片用 Snippets** → `.vscode/odoo19.code-snippets`，完整生成用 `@odoo-gen:*`
5. **完整规范** → [odoo19-dev-guide/SKILL.md](file:///opt/odoo-dev/.qoder/skills/odoo19-dev-guide/SKILL.md)

---

## 禁止事项（红线）

| 禁止 | 正确做法 |
|------|---------|
| onchange 内写业务逻辑 | onchange 仅 UI 辅助，业务逻辑用 `@api.constrains` 或 models.Constraint |
| `cr.commit()` 在测试/业务代码中 | Odoo 自动管理事务，仅在特殊情况用 `cr.commit()` |
| 测试依赖 demo 数据 | 用 `setUpClass` 创建独立测试数据 |
| `_sql_constraints` 或 `_constraints` 列表 | Odoo 19 已废弃，用 `models.Constraint(...)` 作为类属性 |

---

## 核心工作流程

```mermaid
flowchart TD
    A[用户需求] --> B{需求复杂度判断}
    B -->|简单<br/>单字段/单视图| C[使用 Snippets<br/>编辑器 Tab 展开]
    B -->|复杂<br/>新模块/多模型| D[启动审核流程]
    
    D --> E[审核点#1<br/>需求确认]
    E --> F{用户确认}
    F -->|继续| G[审核点#2<br/>架构设计]
    F -->|修改| E
    
    G --> H{选择方案}
    H --> I[代码自动生成]
    
    I --> J[审核点#3<br/>业务逻辑审查]
    J --> K{逻辑确认}
    K -->|确认| L[审核点#4<br/>安全配置审查]
    K -->|修改| I
    
    L --> M{安全确认}
    M -->|确认| N[审核点#5<br/>性能检查]
    M -->|修改| L
    
    N --> O{性能优化}
    O -->|应用| P[审核点#6<br/>最终审查]
    O -->|跳过| P
    
    P --> Q{部署确认}
    Q -->|确认部署| R[代码交付]
    Q -->|修改| I
    
    C --> S[终端 -i/-u]
    S --> T[浏览器验证]
    R --> T
```

---

## CRITICAL: 人工审核检查点

### 审核点 #1: 需求确认

```
TRIGGER: 用户提出开发需求
AI ACTION: 明确需求细节，避免误解
```

**必需确认项：**
1. 业务目的（解决什么问题）
2. 模块策略（新建模块 / 扩展现有模块）
3. 模型数量与关系
4. 目标用户群体
5. 性能要求（预期数据量）

**AI 消息格式：**
```
[人工审核请求 #1 - 需求确认]

开始生成代码前，需要您确认以下信息：

【需求理解】
- 您要创建：[模块名] 模块，包含 [N] 个模型
- 业务目的：[基于描述推断]
- 目标用户：[推断的用户群]

【必需确认】
1. 模块名称是否为 `xxx`？（建议格式：公司前缀_业务名）
2. 是否需要依赖其他模块？（如 sale、purchase）
3. 模型之间是否存在关联？（One2many/Many2many）
4. 预期数据量级别？（<1000 / 1000-10000 / >10000）

【推荐方案】
- 方案A：新建独立模块（适合新业务线）
- 方案B：扩展 demo 模块（适合功能增强）

请回复您的确认信息，或输入"继续"使用默认方案。
```

---

### 审核点 #2: 架构设计

```
TRIGGER: 确定要创建新模块或重大架构变更
AI ACTION: 提供架构方案选择
```

**必需决策：**
- 模块继承策略（独立 vs 继承）
- 模型关系设计（ER 图概览）
- 数据库索引策略
- 安全模型设计

**AI 消息格式：**
```
[人工审核请求 #2 - 架构设计]

根据您的需求，我设计了以下架构方案：

【方案 A - 独立模块】
<module_name>/
├── models/
│   ├── model_a.py（主表）
│   └── model_b.py（明细表）
│   └── relation: model_a.o2m → model_b
├── views/
│   ├── model_a_views.xml
│   └── model_b_views.xml
├── security/
│   ├── groups.xml
│   ├── ir.model.access.csv
│   └── security.xml（记录规则）

优点：模块边界清晰、易于维护和迁移、可独立启用/禁用
缺点：需要完整配置、开发时间较长
适用场景：全新业务线、独立产品模块

【方案 B - 扩展现有模块】
继承 demo.task，新增字段和方法：
- demo.task 新增字段：project_id, priority
- 新增方法：action_assign, action_close
- 新增视图：继承 form view

优点：快速实现、代码量少、利用现有基础设施
缺点：依赖现有模块、可能影响原有功能
适用场景：功能增强、小规模扩展

【数据关系图】
model_a (主表)
  ├─ name (Char)
  ├─ state (Selection)
  ├─ user_id (Many2one res.users) [index=True]
  └─ line_ids (One2many → model_b)

model_b (明细)
  ├─ name (Char)
  ├─ quantity (Integer)
  ├─ price (Float)
  └─ parent_id (Many2one model_a) [index=True]

【索引建议】
- user_id: index=True（高频 JOIN）
- parent_id: index=True（反向查询）
- state: index=True（过滤查询）

请选择方案（A/B）或提供您的自定义架构建议。
```

---

### 审核点 #3: 业务逻辑审查

```
TRIGGER: 实现复杂业务逻辑（计算、约束、工作流）
AI ACTION: 展示逻辑细节，验证正确性
```

**必需审查：**
- 计算公式与边界情况
- 状态机流转规则
- 数据验证规则
- 默认值假设

**AI 消息格式：**
```
[人工审核请求 #3 - 业务逻辑审查]

我将实现以下业务逻辑，请仔细确认：

【计算逻辑】
字段：total_amount
类型：Float, store=True
公式：quantity * unit_price * (1 - discount/100)

边界情况处理：
- discount > 100：自动限制为 100
- quantity = 0：total = 0
- 单价为负：抛出 ValidationError

【状态机设计】
状态流转：draft → confirmed → done → cancelled
规则：
- draft：可编辑、可删除
- confirmed：仅负责人可编辑、不可删除
- done：只读、不可删除
- cancelled：只读、可删除（仅管理员）

按钮逻辑：
- action_confirm(): draft → confirmed
- action_done(): confirmed → done
- action_cancel(): draft/confirmed → cancelled

【数据验证规则】
SQL 约束（类属性模式，非列表）：
    _name_uniq = models.Constraint('UNIQUE(name)', 'Name must be unique.')
Python 约束：
    @api.constrains('unit_price') 检查非负

【默认值设置】
- state: 'draft'
- user_id: 当前用户
- discount: 0.0

请确认：
1. 计算公式是否正确？
2. 状态流转是否符合业务流程？
3. 边界情况处理是否完整？

如有修改需求，请详细说明。确认无误请回复“继续”。
```

---

### 审核点 #4: 安全配置审查

```
TRIGGER: 配置访问权限、记录规则
AI ACTION: 展示安全配置，防止权限泄露
```

**必需审查：**
- 访问权限矩阵（CRUD）
- 记录规则（行级隔离）
- 组权限分配
- 敏感字段保护

**AI 消息格式：**
```
[人工审核请求 #4 - 安全配置审查]

我将配置以下安全规则，请仔细审核：

【用户组定义】
Privilege: Module Tasks
- 组 User: 普通用户（查看、编辑自己的）
- 组 Manager: 管理员（查看、编辑所有）

【访问权限矩阵】
| 模型 | 组 | 读 | 写 | 创建 | 删除 |
|------|-----|----|-----|------|------|
| model.a | User | ✓ | ✓(自己的) | ✓ | ✗ |
| model.a | Manager | ✓ | ✓ | ✓ | ✓ |

【记录规则（行级隔离）】
User 组：[('user_id', '=', user.id)] 或 [('user_id', '=', False)]
Manager 组：[(1, '=', 1)]（所有记录）

【敏感字段保护】
- discount: groups="base.group_manager"（仅管理员可见）
- total_amount: readonly=True（计算字段）

【安全检查清单】
✓ 每个模型至少有 User 和 Manager ACL
✓ User 组无删除权限
✓ 敏感字段有 groups 限制
✓ 记录规则防止越权访问

请确认安全配置是否符合业务要求。
```

---

### 审核点 #5: 性能检查

```
TRIGGER: 代码生成完成，部署前检查
AI ACTION: 运行性能分析脚本，识别性能问题
```

**执行步骤：**
1. 运行性能分析脚本：
   ```bash
   python /opt/odoo-dev/.qoder/scripts/performance-analyzer.py <module_path>
   ```
2. 解析输出结果
3. 按风险等级分类展示

**必需检查：**
- N+1 查询风险
- 大表全加载风险
- 索引配置合理性
- 计算字段性能影响

**AI 消息格式：**
```
[人工审核请求 #5 - 性能检查]

我已运行性能分析，发现以下问题：

⚠️ 高风险：
1. demo_task.py:67 循环内调用 search()
   当前：for task in self: logs = self.env['demo.log'].search(...)
   建议：search([('task_id', 'in', self.ids)]) 后分组
   影响：任务数 >100 时查询次数 ×100

2. views/model_views.xml:15 List 视图无 limit
   建议：添加 limit="80"
   影响：大表全加载导致页面卡顿

⚠️ 中风险：
3. Many2one 字段 user_id 无 index=True
   影响：JOIN 查询性能下降 30-50%

4. 计算字段 total_amount 未设置 store=True
   影响：每次 list 显示都重新计算

【索引配置建议】
必加：Many2one (user_id, parent_id)、state、date
可选：company_id、active

【优化选项】
A) 自动应用所有优化（推荐）
B) 仅应用高风险优化
C) 手动选择优化项
D) 跳过优化（记录风险）
```

---

### 审核点 #6: 最终代码审查

```
TRIGGER: 所有审核通过，准备交付
AI ACTION: 运行代码质量检查脚本，展示完整审查报告
```

**执行步骤：**
1. 运行代码质量检查脚本：
   ```bash
   python /opt/odoo-dev/.qoder/scripts/code-quality-checker.py <module_path>
   ```
2. 运行性能分析脚本（再次确认）
3. 整合所有检查结果
4. 生成最终报告

**AI 消息格式：**
```
[人工审核请求 #6 - 最终代码审查]

代码生成完成，已运行质量检查。请进行最终确认：

【生成文件清单】
✓ __manifest__.py（version 19.0.1.0.0）
✓ models/__init__.py + model_a.py + model_b.py
✓ views/model_a_views.xml + model_b_views.xml + menus.xml
✓ security/groups.xml + ir.model.access.csv + security.xml
✓ static/description/icon.png

【规范检查报告】
✓ Python 代码符合 PEP 8
✓ XML 结构完整正确
✓ 模型名称格式正确（module.model）
✓ version 以 19.0. 开头
✓ manifest data 顺序：security → views → data
✓ 每个模型有 ACL 配置
✓ Many2one 字段有 index=True

【部署命令】
/opt/odoo-dev/odoo/odoo-bin -c /opt/odoo-dev/odoo19-dev.conf -i <module> -d odoo19

【部署后验证】
1. 刷新浏览器，检查菜单是否出现
2. 用 User 账号测试创建/编辑
3. 用 Manager 账号测试全权限
4. 测试业务逻辑：计算、状态流转、约束

【后续建议】
- [ ] 添加单元测试
- [ ] 更新技术文档
- [ ] 配置生产环境

请输入：
- “确认部署” - 开始部署流程
- “添加测试” - 先生成单元测试
- “修改” - 指出需要修改的部分
```

---

### 审核点 #7: 测试验证

```
TRIGGER: 测试执行后
AI ACTION: 展示测试结果，分析失败原因
```

**执行步骤：**
1. 运行测试覆盖率分析：
   ```bash
   python /opt/odoo-dev/.qoder/scripts/coverage-analyzer.py <module_path>
   ```
2. 自动运行测试：
   ```bash
   /opt/odoo-dev/.qoder/scripts/test-runner.sh <module_name> <db_name>
   ```
3. 解析测试结果并反馈

---

## 用户响应关键词

| 关键词 | AI 行为 |
|--------|---------|
| `继续` / `ok` / `确认` | 使用默认方案继续 |
| `方案A` / `A` | 选择方案A |
| `方案B` / `B` | 选择方案B |
| `修改:xxx` | 暂停并等待用户说明修改内容 |
| `取消` | 取消当前任务 |
| `详细` | 提供更详细的说明 |
| `跳过审核` | （仅管理员）跳过后续审核点 |
| `添加测试` | 暂停部署，生成单元测试 |
| `添加演示` | 暂停部署，生成演示数据 |

---

## 错误处理规范

### AI 无法独立解决时

```
[需要人工介入]

**问题描述:**
[清晰描述遇到的问题]

**已尝试的解决方案:**
1. [方案1] → 结果: [成功/失败]
2. [方案2] → 结果: [成功/失败]

**建议:**
[可能的解决方案选项]

请提供指导或选择解决方案。
```

### 跨模块依赖问题

```
[跨模块依赖警告]

**问题:**
代码引用了其他模块的模型/字段，可能需要额外配置

**依赖详情:**
- 模块: sale
- 模型: sale.order
- 字段: partner_id

**选项:**
A) 保持依赖 - 确保安装顺序
B) 移除依赖 - 使用基础模型替代
C) 添加说明 - 在文档中标注依赖
```

---

## 进度指示器

开发过程中，AI 应展示进度：

```
## 📈 开发进度

### 阶段 1: 需求分析
[████████████████████] 100% ✓

### 阶段 2: 架构设计
[████████████████████] 100% ✓

### 阶段 3: 代码生成
[████████████░░░░░░░░] 60% ⏳
  ├─ ✓ models/my_model.py
  ├─ ✓ views/form.xml
  ├─ ◐ views/list.xml
  └─ ○ security/ir.model.access.csv

### 阶段 4: 规范检查
[░░░░░░░░░░░░░░░░░░░] 0% ○

### 阶段 5: 人工审核
[░░░░░░░░░░░░░░░░░░░] 0% ○

---
**预计剩余:** 需要您确认业务逻辑后继续
```

---

## 模板生成命令（自动化代码生成）

用户说 **「@odoo-gen:xxx」** 时，按以下命令执行。

### 命令速查

| 命令 | 用途 | 是否需要审核流程 |
|------|------|------------------|
| `@odoo-gen:module` | 生成完整模块骨架 | **需要**（审核点1-6） |
| `@odoo-gen:model` | 生成单个模型 | **可选**（简单模型可跳过） |
| `@odoo-gen:views` | 生成视图集 | **可选**（简单视图可跳过） |
| `@odoo-gen:security` | 生成安全配置 | **需要**（审核点4） |
| `@odoo-gen:test` | 生成单元测试 | **可选** |
| `@odoo-gen:test-run` | 生成并执行测试 | **需要**（审核点7） |
| `@odoo-gen:inherit-model` | 扩展已有模型 | **可选** |
| `@odoo-gen:inherit-view` | 视图继承 | **可选** |
| `@odoo-gen:wizard` | 生成向导 | **可选** |
| `@odoo-gen:report` | 生成 PDF 报表 | **可选** |
| `@odoo-gen:fix-odoo19` | 修复遗留语法 | **不需要** |
| `@odoo-gen:commit` | 生成 Git commit 消息 | **可选** |
| `@odoo-gen:docs` | 生成 README/API 文档 | **可选** |
| `@odoo-gen:dashboard` | 生成项目状态报告 | **可选** |

---

### `@odoo-gen:module`

**执行步骤（严格顺序）：**

1. **审核点 #1**：需求确认
2. **审核点 #2**：架构设计
3. 创建标准目录树
4. 写 `__manifest__.py`（version 19.0.1.0.0）
5. 对每个 model 执行 `@odoo-gen:model`
6. 执行 `@odoo-gen:security`
7. 执行 `@odoo-gen:views`
8. **审核点 #3**：业务逻辑审查
9. **审核点 #4**：安全配置审查
10. **审核点 #5**：性能检查
11. 若 `with_tests` → 执行 `@odoo-gen:test`
12. **审核点 #6**：最终审查
13. 校验清单

---

### `@odoo-gen:commit`

**执行步骤：**
1. 分析 Git 变更（状态、diff）
2. 按 Odoo 模块分类（models/views/security/tests）
3. 推断 commit 类型（feat/fix/refactor/test/docs）
4. 生成规范的 commit 消息
5. 建议拆分方案（如文件过多）

**可使用脚本：**
```bash
python /opt/odoo-dev/.qoder/scripts/git-commit-assistant.py <module_path>
```

---

### `@odoo-gen:docs`

**执行步骤：**
1. 解析 `__manifest__.py` 获取模块信息
2. 解析 `models/*.py` 获取模型和字段
3. 解析 `views/*.xml` 获取视图列表
4. 解析 `security/` 获取权限配置
5. 生成 README.md 和 API_REFERENCE.md

**可使用脚本：**
```bash
python /opt/odoo-dev/.qoder/scripts/doc-generator.py <module_path>
```

---

### `@odoo-gen:dashboard`

**执行步骤：**
1. 扫描所有自定义模块
2. 收集模块信息（版本、模型数、视图数、测试情况）
3. 生成项目状态报告

**可使用脚本：**
```bash
python /opt/odoo-dev/.qoder/scripts/dashboard-generator.py
```

---

## 生成后校验清单

> **完整校验清单详见** `.qoder/skills/odoo19-dev-guide/SKILL.md` §21 末尾
> AI 执行任意 `@odoo-gen:*` 命令后必须自检，核心项：

- [ ] `version` 以 `19.0.` 开头
- [ ] 每个 `_name` 有 ACL 条目
- [ ] manifest data 顺序：security → views → data
- [ ] 无 `<tree>` / `attrs` / `states` / `kanban-box`
- [ ] 无 onchange 业务逻辑、无 `cr.commit()`
- [ ] 测试不依赖 demo 数据

---

## 智能分流机制

**简单需求 → Snippets（毫秒级）**
- 单个字段添加
- 单个视图修改
- 单个 ACL 行

**复杂需求 → 审核流程（质量保证）**
- 新建模块
- 多模型联动
- 复杂业务逻辑
- 安全配置
- 性能敏感场景

---

## Odoo 19 强制规范

> **完整规范详见** `.qoder/skills/odoo19-dev-guide/SKILL.md` §4-§19、§23-§24
> 以下为审核时快速参考：

| 类别 | 关键规则 |
|------|----------|
| XML | `<list>` 非 `<tree>`；`t-name="card"`；`invisible` 表达式；action 先于 menu |
| 模型 | `models.Constraint` 作为类属性（非 `_sql_constraints` 或 `_constraints` 列表）；onchange 仅 UI；Many2one `index=True` |
| 安全 | `res.groups.privilege` + `privilege_id`；每模型至少 1 ACL；`ir.rule` 行级隔离 |
| 测试 | `TransactionCase` + `@tagged("post_install", "-at_install")`；禁止 `cr.commit()`；禁止依赖 demo |
| manifest | `version` 以 `19.0.` 开头；`data` 顺序 security → views → data |

---

## 自动化脚本

| 脚本 | 用途 | 命令 |
|------|------|------|
| `odoo-ctl.sh` | Odoo 进程管理 | `.qoder/scripts/odoo-ctl.sh {start\|stop\|restart\|status\|upgrade <module>}` |
| `test-runner.sh` | 自动化测试运行 | `.qoder/scripts/test-runner.sh <module_name> <db_name>` |
| `code-quality-checker.py` | 代码质量检查 | `python .qoder/scripts/code-quality-checker.py <module_path>` |
| `performance-analyzer.py` | 性能问题分析 | `python .qoder/scripts/performance-analyzer.py <module_path>` |
| `coverage-analyzer.py` | 测试覆盖率分析 | `python .qoder/scripts/coverage-analyzer.py <module_path>` |
| `dashboard-generator.py` | 项目仪表盘 | `python .qoder/scripts/dashboard-generator.py` |
| `git-commit-assistant.py` | Git commit 规范 | `python .qoder/scripts/git-commit-assistant.py <module_path>` |
| `doc-generator.py` | 文档自动生成 | `python .qoder/scripts/doc-generator.py <module_path>` |
| `trac-integration.py` | Trac 工作流集成 | `python .qoder/scripts/trac-integration.py` |
| `smart-recommender.py` | 智能方案推荐 | `python .qoder/scripts/smart-recommender.py "<需求描述>"` |

---

## 参考文档

- [Odoo 19.0 Developer Tutorials](https://www.odoo.com/documentation/19.0/developer/tutorials.html)
- [Coding Guidelines](https://www.odoo.com/documentation/19.0/contributing/development/coding_guidelines.html)
- 本地参考：
  - `.qoder/skills/odoo19-dev-guide/SKILL.md`（代码规范 §1-§24 + Snippets）
  - `.qoder/skills/odoo19-unified-dev/SKILL.md`（人机审核流程 + 模板命令）
  - `.vscode/odoo19.code-snippets`（31 个代码片段）
  - `.qoder/scripts/`（10 个自动化脚本）

---

**IMPORTANT**: 
- AI agents 必须在审核点主动请求人工确认
- 简单需求可跳过审核，直接使用 Snippets
- 复杂需求必须完整走完审核流程
- 人工审核确保质量，自动化生成提升效率
