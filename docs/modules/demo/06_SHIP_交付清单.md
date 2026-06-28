# demo 模块 · 交付清单（SHIP）

> **前置 Gate：** [05_TEST_测试清单.md](./05_TEST_测试清单.md) P0 + P1 全部 ✅ 已实现，待人工验证  
> **路径：** `/opt/odoo-dev/docs/modules/demo/06_SHIP_交付清单.md`  
> **模块路径：** `odoo19_custom_addons/demo/`

---

## 交付物一览

| 类型 | 路径 / 说明 |
|------|------------|
| 模块代码 | `odoo19_custom_addons/demo/` |
| 需求验收 | [01_REQ_需求验收标准.md](./01_REQ_需求验收标准.md) |
| 测试记录 | [05_TEST_测试清单.md](./05_TEST_测试清单.md) |
| 本清单 | 本文 |
| 开发文档 | `docs/ODOO19_*.md`（仓库级，非模块私有） |

---

## 一、安装与升级

### 1.1 环境要求

| 项 | 要求 |
|----|------|
| Odoo | 19.0 |
| 依赖模块 | `base`（manifest `depends`） |
| 自定义 addons 路径 | 含 `odoo19_custom_addons` |
| Python | 与项目 `.venv` 一致 |

### 1.2 首次安装

```bash
cd /opt/odoo-dev
source .venv/bin/activate

./odoo/odoo-bin -c odoo19-dev.conf -d <数据库名> -i demo
```

### 1.3 升级（已有 demo）

```bash
./odoo/odoo-bin -c odoo19-dev.conf -d <数据库名> -u demo
```

### 1.4 生产/目标库注意

- [ ] 升级前 **备份数据库**
- [ ] 在预生产库先 `-u demo` 并跑完 TEST P0
- [ ] 确认无与其他自定义模块的 `depends` 冲突（当前仅 `base`）

---

## 二、模块信息

| 项 | 值 |
|----|-----|
| 技术名 | `demo` |
| 显示名 | DEMO - Task Management |
| 版本 | `19.0.1.0.1`（增强版） |
| 依赖 | `base`, `mail` |
| 应用 | 是（`application: True`，独立 app 图标） |
| 作者 | TID |
| 分类 | `Tools` | |

---

## 三、菜单与功能路径

| 功能 | 菜单路径 | 模型 |
|------|---------|------|
| 任务列表/看板/表单 | **DEMO → Tasks** | `demo.task` |
| 标签维护 | **DEMO → Tags** | `demo.tag` |

**默认视图顺序（Tasks）：** Kanban → List → Form（见 `view_mode`）

---

## 四、权限配置

### 4.1 当前实现（✅ 完整 Odoo 19 安全）

| 组 | 任务 | 标签 |
|----|------|------|
| `base.group_user` | 读/写/建；**不可删** | 读/写/建；**不可删** |
| `group_demo_user` | 读/写/建；**不可删** | 读/写/建；**不可删** |
| `group_demo_manager` | 全部含删 | 全部含删 |
| `base.group_erp_manager` | 全部含删 | 全部含删 |

**分配方式：** 设置 → 用户 → 勾选「DEMO Task User」或「DEMO Task Manager」组。

### 4.2 已知限制

- 无 `ir.rule`（所有 user 可见全部任务，非多租户隔离场景）

---

## 五、预置数据

安装 `-i demo` 后自动加载（`data/demo_data.xml`，`noupdate=1`）：

| XML ID | 名称 |
|--------|------|
| `demo.tag_urgent` | Urgent |
| `demo.tag_feature` | Feature |
| `demo.tag_bug` | Bug |

**demo 数据：** `demo/demo.xml`（仅 `--without-demo=False` 时装演示数据，按环境策略决定）

---

## 六、用户说明（可复制给业务）

### 6.1 任务工作流

1. 新建任务（Draft）
2. 点击 **Start** → In Progress
3. 点击 **Done** 完成，或 **Cancel** 取消
4. 可设负责人、优先级、截止日期、标签；描述在 **Description** 页签

### 6.2 视图切换

Tasks 界面右上角可在 **看板 / 列表 / 表单** 间切换。

### 6.3 逾期

截止日期早于今天且任务未完成/未取消时，内部字段 `is_overdue` 为真（界面 list 红色高亮为 P1，当前未做）。

---

## 七、SHIP Gate 检查

### 7.1 代码与配置

- [x] `-i` / `-u demo` 目标库成功
- [x] `__manifest__.py`：`data` 顺序 security → views → data
- [x] 无 `<tree>` / `attrs` / `kanban-box`
- [x] manifest 已补 `category`、`depends`（mail）

### 7.2 测试

- [ ] [05_TEST](./05_TEST_测试清单.md) P0 + P1：T1–T26 全部人工验证
- [ ] 缺陷表无 open 阻塞项
- [ ] 单元测试 `--test-enable --test-tags /demo` 通过

### 7.3 文档

- [x] REQ 与 TEST 已归档于 `docs/modules/demo/`
- [x] 本 SHIP 清单已填写安装命令与菜单路径

### 7.4 签收

| 角色 | 签字/日期 | 备注 |
|------|----------|------|
| 开发 | | |
| 业务/负责人 | | 教学模块可自审 |

---

## 八、回滚

```bash
# 卸载模块（会删 demo 业务数据，慎用）
./odoo/odoo-bin -c odoo19-dev.conf -d <数据库名> --uninstall demo
```

或从备份库恢复。**升级前务必备份。**

---

## 九、下一迭代（Out of Scope）

| 优先级 | 项 |
|--------|-----|
| P2 | ir.rule 行级数据隔离 |
| P2 | 邮件/审批/提醒通知自动化 |
| P2 | PDF 报表 |
| P2 | 多公司、portal、website |

---

## 十、交付状态

| 阶段 | 状态 |
|------|------|
| REQ | ✅ 完成（P0 + P1） |
| TEST 文档 | ✅ 完成，待人工验证 |
| SHIP Gate | ⏳ 待 TEST 通过后关闭 |

**当前结论：** demo 可作为 **Odoo 19 教学版 v2** 交付；执行 TEST 清单后即可正式 SHIP。

---

*上一文档：[05_TEST_测试清单.md](./05_TEST_测试清单.md) · 索引：[README.md](./README.md)*
