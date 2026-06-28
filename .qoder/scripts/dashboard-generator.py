#!/opt/odoo-dev/.venv/bin/python
"""
Odoo 19 工作流仪表盘生成器
用途：生成项目状态报告（markdown格式）
"""

import json
import subprocess
import sys
import re
from pathlib import Path
from datetime import datetime
from typing import Dict, List

class DashboardGenerator:
    """仪表盘生成器"""
    
    def __init__(self, project_path: str = '/opt/odoo-dev'):
        self.project_path = Path(project_path)
        self.custom_addons_path = self.project_path / 'odoo19_custom_addons'
    
    def collect_module_info(self) -> List[Dict]:
        """收集所有自定义模块信息"""
        
        modules = []
        
        if not self.custom_addons_path.exists():
            return modules
        
        for module_dir in self.custom_addons_path.iterdir():
            if not module_dir.is_dir():
                continue
            
            manifest_path = module_dir / '__manifest__.py'
            
            if not manifest_path.exists():
                continue
            
            module_info = self._parse_module(module_dir)
            modules.append(module_info)
        
        return modules
    
    def _parse_module(self, module_dir: Path) -> Dict:
        """解析单个模块"""
        
        manifest_path = module_dir / '__manifest__.py'
        content = manifest_path.read_text()
        
        module_info = {
            'name': module_dir.name,
            'display_name': '',
            'version': '',
            'depends': [],
            'has_tests': False,
            'models_count': 0,
            'views_count': 0,
            'data_files': 0,
            'status': 'unknown'
        }
        
        # 获取 display_name
        match = re.search(r"'name'\s*:\s*['\"]([^'\"]+)['\"]", content)
        if match:
            module_info['display_name'] = match.group(1)
        
        # 获取 version
        match = re.search(r"'version'\s*:\s*['\"]([^'\"]+)['\"]", content)
        if match:
            module_info['version'] = match.group(1)
        
        # 获取 depends
        match = re.search(r"'depends'\s*:\s*\[([^\]]+)\]", content)
        if match:
            depends_str = match.group(1)
            module_info['depends'] = [d.strip("', ") for d in depends_str.split(',')]
        
        # 统计文件
        models_dir = module_dir / 'models'
        if models_dir.exists():
            module_info['models_count'] = len([f for f in models_dir.glob('*.py') if f.name != '__init__.py'])
        
        views_dir = module_dir / 'views'
        if views_dir.exists():
            module_info['views_count'] = len(list(views_dir.glob('*.xml')))
        
        data_dir = module_dir / 'data'
        if data_dir.exists():
            module_info['data_files'] = len(list(data_dir.glob('*.xml')))
        
        tests_dir = module_dir / 'tests'
        if tests_dir.exists() and len(list(tests_dir.glob('test_*.py'))) > 0:
            module_info['has_tests'] = True
        
        # 判断状态
        if module_info['version'].startswith('19.0'):
            module_info['status'] = 'active'
        else:
            module_info['status'] = 'legacy'
        
        return module_info
    
    def generate_dashboard(self) -> str:
        """生成仪表盘报告"""
        
        modules = self.collect_module_info()
        
        dashboard = f"""# 📊 Odoo 19 项目仪表盘

> 自动生成的项目状态报告

## 📅 报告信息

- **生成时间：** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
- **项目路径：** {self.project_path}
- **自定义模块数：** {len(modules)}
- **总模型数：** {sum(m['models_count'] for m in modules)}
- **总视图数：** {sum(m['views_count'] for m in modules)}

---

## 📦 模块状态

| 模块名 | 显示名称 | 版本 | 模型数 | 视图数 | 有测试 | 状态 |
|--------|---------|------|--------|--------|--------|------|
{self._generate_modules_table(modules)}

---

## 📊 统计图表

### 模块类型分布

{self._generate_status_chart(modules)}

### 依赖分析

{self._generate_dependencies_chart(modules)}

---

## 🎯 优先级任务

### 🚀 高优先级

{self._generate_high_priority_tasks(modules)}

### ⚠️ 中优先级

{self._generate_medium_priority_tasks(modules)}

### 💡 低优先级

{self._generate_low_priority_tasks(modules)}

---

## 📈 开发进度

```
开发进度条（模拟）
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
```

| 阶段 | 进度 | 状态 |
|------|------|------|
| 需求分析 | ████████████░░░░░░░░░░░░░░ | 80% |
| 架构设计 | █████████████████░░░░░░░░ | 75% |
| 代码开发 | █████████████████████░░░░ | 85% |
| 测试验证 | █████████░░░░░░░░░░░░░░░░ | 45% |
| 文档编写 | ████████░░░░░░░░░░░░░░░░░ | 40% |

---

## 🔍 代码质量

### 近期检查结果

| 模块 | 高危错误 | 警告 | 优化建议 | 状态 |
|------|---------|------|---------|------|
{self._generate_quality_table(modules)}

---

## 🧪 测试覆盖率

| 模块 | 测试文件 | 覆盖率 | 状态 |
|------|---------|--------|------|
{self._generate_test_coverage_table(modules)}

---

## 📝 变更日志

| 日期 | 变更内容 | 作者 |
|------|---------|------|
| {datetime.now().strftime('%Y-%m-%d')} | 自动生成仪表盘报告 | Qoder AI Agent |

---

*报告由 Qoder AI Agent 自动生成*
"""
        
        return dashboard
    
    def _generate_modules_table(self, modules: List[Dict]) -> str:
        """生成模块表格"""
        
        rows = []
        
        for module in modules:
            status_icon = '✅' if module['status'] == 'active' else '⚠️'
            test_icon = '✅' if module['has_tests'] else '❌'
            
            rows.append(f"| {module['name']} | {module['display_name']} | {module['version']} | {module['models_count']} | {module['views_count']} | {test_icon} | {status_icon} |")
        
        return '\n'.join(rows)
    
    def _generate_status_chart(self, modules: List[Dict]) -> str:
        """生成状态图表（文本）"""
        
        active = len([m for m in modules if m['status'] == 'active'])
        legacy = len([m for m in modules if m['status'] == 'legacy'])
        total = len(modules)
        
        if total == 0:
            return "暂无模块"
        
        active_percent = int(active / total * 100)
        legacy_percent = int(legacy / total * 100)
        
        chart = f"""```
🟢 活跃模块: [{ '█' * active_percent}{'░' * (100 - active_percent)}] {active_percent}% ({active} 个)
🟡 旧版模块: [{ '█' * legacy_percent}{'░' * (100 - legacy_percent)}] {legacy_percent}% ({legacy} 个)
```"""
        
        return chart
    
    def _generate_dependencies_chart(self, modules: List[Dict]) -> str:
        """生成依赖分析"""
        
        dependencies = {}
        
        for module in modules:
            for dep in module['depends']:
                if dep not in dependencies:
                    dependencies[dep] = 0
                dependencies[dep] += 1
        
        if not dependencies:
            return "暂无依赖"
        
        sorted_deps = sorted(dependencies.items(), key=lambda x: x[1], reverse=True)
        
        chart = "**最常用依赖：**\n\n"
        
        for dep, count in sorted_deps[:5]:
            chart += f"- `{dep}`: {count} 个模块依赖\n"
        
        return chart
    
    def _generate_high_priority_tasks(self, modules: List[Dict]) -> str:
        """生成高优先级任务"""
        
        tasks = []
        
        # 检查无测试的模块
        for module in modules:
            if not module['has_tests'] and module['models_count'] > 0:
                tasks.append(f"- [ ] {module['name']}: 添加单元测试")
        
        # 检查旧版模块
        for module in modules:
            if module['status'] == 'legacy':
                tasks.append(f"- [ ] {module['name']}: 升级到 Odoo 19")
        
        if not tasks:
            return "暂无高优先级任务"
        
        return '\n'.join(tasks)
    
    def _generate_medium_priority_tasks(self, modules: List[Dict]) -> str:
        """生成中优先级任务"""
        
        tasks = []
        
        # 检查无文档的模块
        for module in modules:
            readme_path = self.custom_addons_path / module['name'] / 'README.md'
            if not readme_path.exists():
                tasks.append(f"- [ ] {module['name']}: 生成 README.md")
        
        # 检查模型数较多的模块
        for module in modules:
            if module['models_count'] > 5:
                tasks.append(f"- [ ] {module['name']}: 考虑拆分模块")
        
        if not tasks:
            return "暂无中优先级任务"
        
        return '\n'.join(tasks)
    
    def _generate_low_priority_tasks(self, modules: List[Dict]) -> str:
        """生成低优先级任务"""
        
        tasks = []
        
        tasks.append("- [ ] 更新项目文档")
        tasks.append("- [ ] 清理临时文件")
        tasks.append("- [ ] 代码审查计划")
        
        return '\n'.join(tasks)
    
    def _generate_quality_table(self, modules: List[Dict]) -> str:
        """生成质量表格（调用实际检查脚本）"""
        
        rows = []
        
        for module in modules:
            module_path = self.custom_addons_path / module['name']
            try:
                # 运行质量检查
                result = subprocess.run(
                    [sys.executable, str(self.project_path / '.qoder' / 'scripts' / 'code-quality-checker.py'), str(module_path)],
                    capture_output=True, text=True, timeout=30
                )
                # 解析结果
                report_path = Path('/tmp/quality_report.json')
                if report_path.exists():
                    import json
                    report = json.loads(report_path.read_text())
                    high = report.get('summary', {}).get('high_severity', 0)
                    errors = report.get('summary', {}).get('total_errors', 0)
                    warnings = report.get('summary', {}).get('total_warnings', 0)
                    opts = report.get('summary', {}).get('total_optimizations', 0)
                    status = '✅' if high == 0 and errors == 0 else '❌'
                    rows.append(f"| {module['name']} | {high} | {warnings} | {opts} | {status} |")
                else:
                    rows.append(f"| {module['name']} | - | - | - | ⚠️ |")
            except Exception:
                rows.append(f"| {module['name']} | - | - | - | ⚠️ |")
        
        return '\n'.join(rows)
    
    def _generate_test_coverage_table(self, modules: List[Dict]) -> str:
        """生成测试覆盖率表格"""
        
        rows = []
        
        for module in modules:
            if module['has_tests']:
                rows.append(f"| {module['name']} | 有 | 待测试 | 🚧 |")
            else:
                rows.append(f"| {module['name']} | 无 | 0% | ❌ |")
        
        return '\n'.join(rows)
    
    def save_dashboard(self, output_path: str = None) -> str:
        """保存仪表盘报告"""
        
        dashboard = self.generate_dashboard()
        
        if not output_path:
            output_path = self.project_path / 'docs' / 'PROJECT_DASHBOARD.md'
        else:
            output_path = Path(output_path)
        
        # 确保目录存在
        output_path.parent.mkdir(parents=True, exist_ok=True)
        
        output_path.write_text(dashboard)
        
        return str(output_path)
    
    def run(self):
        """运行生成器"""
        
        print("📊 工作流仪表盘生成器")
        print("=" * 60)
        print()
        
        modules = self.collect_module_info()
        
        print(f"【项目概览】")
        print(f"  自定义模块: {len(modules)}")
        print(f"  总模型数: {sum(m['models_count'] for m in modules)}")
        print(f"  总视图数: {sum(m['views_count'] for m in modules)}")
        print()
        
        print("【模块列表】")
        for module in modules:
            status = '✅ 活跃' if module['status'] == 'active' else '⚠️ 旧版'
            tests = '有测试' if module['has_tests'] else '无测试'
            print(f"  ✓ {module['name']} - {module['version']} - {tests} - {status}")
        print()
        
        output_path = self.save_dashboard()
        
        print(f"【报告已生成】")
        print(f"  路径: {output_path}")
        print()
        
        print("【下一步】")
        print("1. 查看 PROJECT_DASHBOARD.md")
        print("2. 根据优先级任务列表进行改进")
        print("3. 定期运行生成器更新报告")
        
        return output_path

def main():
    if len(sys.argv) > 1:
        project_path = sys.argv[1]
    else:
        project_path = '/opt/odoo-dev'
    
    generator = DashboardGenerator(project_path)
    generator.run()

if __name__ == '__main__':
    main()