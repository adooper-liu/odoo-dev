#!/opt/odoo-dev/.venv/bin/python
"""
Odoo 19 代码质量自动检查器
用途：集成 PEP8、Odoo 规范、最佳实践检查
"""

import os
import sys
import subprocess
import json
import re
from pathlib import Path
from typing import List, Dict, Any
from datetime import datetime

class CodeQualityChecker:
    """代码质量检查器"""
    
    def __init__(self, module_path: str):
        self.module_path = Path(module_path)
        self.checks = []
        self.warnings = []
        self.errors = []
        self.optimizations = []
    
    def run_pylint_odoo(self):
        """运行 pylint-odoo 检查"""
        
        try:
            # 检查 pylint-odoo 是否安装
            result = subprocess.run(
                [sys.executable, '-m', 'pylint', '--version'],
                capture_output=True,
                text=True
            )
            
            if result.returncode != 0:
                self.warnings.append({
                    'type': 'PYLINT_NOT_INSTALLED',
                    'message': 'pylint 未安装，跳过自动 lint',
                    'suggestion': '安装：pip install pylint pylint-odoo'
                })
                return
            
            # 运行 pylint 检查（模拟）
            self._simulate_pylint_checks()
            
        except Exception as e:
            self.warnings.append({
                'type': 'PYLINT_ERROR',
                'message': f'pylint 执行失败：{str(e)}',
                'suggestion': '检查环境配置'
            })
    
    def _simulate_pylint_checks(self):
        """模拟 pylint 检查（实际环境需安装 pylint-odoo）"""
        
        # 扫描 Python 文件
        for py_file in self.module_path.glob('models/*.py'):
            if py_file.name == '__init__.py':
                continue
            
            self._check_python_file(py_file)
        
        # 扫描测试文件
        tests_dir = self.module_path / 'tests'
        if tests_dir.exists():
            for test_file in tests_dir.glob('test_*.py'):
                self._check_test_file(test_file)
    
    def _check_python_file(self, file_path: Path):
        """检查 Python 文件"""
        
        content = file_path.read_text()
        lines = content.split('\n')
        
        # 1. PEP8 检查
        self._check_pep8(file_path, lines)
        
        # 2. Odoo 规范检查
        self._check_odoo_guidelines(file_path, content)
        
        # 3. 性能检查（复用 performance-analyzer）
        self._check_performance_patterns(file_path, content)
        
        # 4. 安全检查
        self._check_security_patterns(file_path, content)
    
    def _check_pep8(self, file_path: Path, lines: List[str]):
        """PEP8 格式检查"""
        
        for idx, line in enumerate(lines, 1):
            # E501 - 行长度
            if len(line) > 120:
                self.warnings.append({
                    'file': file_path.name,
                    'line': idx,
                    'code': 'E501',
                    'type': 'PEP8_LINE_LENGTH',
                    'message': f'行长度 {len(line)} > 120（项目标准）',
                    'severity': 'LOW',
                    'suggestion': '拆分长行或使用括号换行'
                })
            
            # 检查缩进
            if line and not line.startswith('#'):
                indent = len(line) - len(line.lstrip())
                if indent % 4 != 0:
                    self.errors.append({
                        'file': file_path.name,
                        'line': idx,
                        'code': 'E111',
                        'type': 'PEP8_INDENTATION',
                        'message': '缩进不一致',
                        'severity': 'MEDIUM',
                        'suggestion': '使用 4 空格缩进'
                    })
    
    def _check_odoo_guidelines(self, file_path: Path, content: str):
        """Odoo 编码规范检查"""
        
        # 1. 检查 _constraints 列表模式（Odoo 19 已废弃）
        if re.search(r'_constraints\s*=\s*\[', content):
            self.errors.append({
                'file': file_path.name,
                'type': 'ODOO_DEPRECATED_API',
                'message': '使用 _constraints 列表模式（Odoo 19 已废弃）',
                'severity': 'HIGH',
                'suggestion': '使用 models.Constraint(...) 作为独立类属性'
            })
        
        # 2. 检查 onchange 业务逻辑
        if re.search(r'@api\.onchange', content):
            # 检查是否有非 UI 逻辑
            onchange_blocks = re.findall(r'@api\.onchange.*?\n(?:.*?\n)*?(?=\n\s*@api|\n\s*def |\n\s*class |\Z)', content)
            
            for block in onchange_blocks:
                if re.search(r'\.(write|create|search|unlink)\s*\(', block):
                    self.errors.append({
                        'file': file_path.name,
                        'type': 'ODOO_ONCHANGE_BUSINESS_LOGIC',
                        'message': 'onchange 方法包含业务逻辑（仅用于 UI）',
                        'severity': 'HIGH',
                        'suggestion': '业务逻辑应使用 compute/constrains/CRUD'
                    })
        
        # 3. 检查 _sql_constraints（应使用 models.Constraint）
        if '_sql_constraints' in content:
            self.errors.append({
                'file': file_path.name,
                'type': 'ODOO_OLD_SQL_CONSTRAINT',
                'message': '使用旧式 _sql_constraints（Odoo 19 已废弃）',
                'severity': 'HIGH',
                'suggestion': '使用 Odoo 19 的 models.Constraint(...) 作为类属性'
            })
        
        # 4. 检查方法顺序
        method_order = self._check_method_order(content)
        if not method_order['correct']:
            self.optimizations.append({
                'file': file_path.name,
                'type': 'ODOO_METHOD_ORDER',
                'message': '方法顺序不符合 Odoo 规范',
                'severity': 'LOW',
                'suggestion': '顺序：字段 → compute → constrains → onchange → CRUD → action'
            })
    
    def _check_method_order(self, content: str) -> Dict:
        """检查方法定义顺序"""
        
        # Odoo 规范顺序：
        # 1. 私有属性
        # 2. 字段定义
        # 3. compute 方法
        # 4. constrains/onchange 方法
        # 5. CRUD 方法
        # 6. action 方法
        
        method_pattern = r'def (\w+)\(.*?\):'
        methods = re.findall(method_pattern, content)
        
        # 简化检查：确保 action_* 在最后
        action_methods = [m for m in methods if m.startswith('action_')]
        other_methods = [m for m in methods if not m.startswith('action_')]
        
        # 检查是否 action 在最后
        if action_methods:
            last_action_idx = methods.index(action_methods[-1])
            for method in other_methods:
                if methods.index(method) > last_action_idx:
                    return {'correct': False, 'message': 'action 方法应在最后'}
        
        return {'correct': True}
    
    def _check_performance_patterns(self, file_path: Path, content: str):
        """性能模式检查"""
        
        # 检查 search() 无 limit
        if re.search(r'\.search\([^)]*\)', content):
            if 'limit=' not in content:
                self.optimizations.append({
                    'file': file_path.name,
                    'type': 'PERFORMANCE_SEARCH_LIMIT',
                    'message': 'search() 未指定 limit',
                    'severity': 'MEDIUM',
                    'suggestion': '添加 limit 防止大表全加载'
                })
        
        # 检查循环内操作
        loop_pattern = r'for\s+\w+\s+in\s+self[^:]*:.*?(?:\.write\(|\.search\(|\.unlink\()'
        if re.search(loop_pattern, content):
            self.errors.append({
                'file': file_path.name,
                'type': 'PERFORMANCE_N1_QUERY',
                'message': '循环内调用 ORM 方法',
                'severity': 'HIGH',
                'suggestion': '使用批量操作或 filtered()'
            })
    
    def _check_security_patterns(self, file_path: Path, content: str):
        """安全模式检查"""
        
        # 1. 检查 sudo() 使用
        if re.search(r'\.sudo\(\)', content):
            sudo_count = len(re.findall(r'\.sudo\(\)', content))
            
            if sudo_count > 3:
                self.warnings.append({
                    'file': file_path.name,
                    'type': 'SECURITY_SUDO_OVERUSE',
                    'message': f'sudo() 使用过多（{sudo_count} 次）',
                    'severity': 'MEDIUM',
                    'suggestion': 'sudo() 应谨慎使用，检查权限配置'
                })
        
        # 1. 检查硬编码 ID（排除常见默认值如 0, 1）
        if re.search(r'(?<!default= )\b= \d{2,}', content):
            self.warnings.append({
                'file': file_path.name,
                'type': 'SECURITY_HARDCODED_ID',
                'message': '发现硬编码 ID',
                'severity': 'MEDIUM',
                'suggestion': '使用 ref() 或动态查询'
            })
        
        # 2. 检查 SQL 注入风险
        if re.search(r'cr\.execute\(.*%s', content):
            self.errors.append({
                'file': file_path.name,
                'type': 'SECURITY_SQL_INJECTION',
                'message': '可能的 SQL 注入风险',
                'severity': 'HIGH',
                'suggestion': '使用 ORM API 或参数化查询'
            })
    
    def _check_test_file(self, file_path: Path):
        """检查测试文件"""
        
        content = file_path.read_text()
        
        # 1. 检查依赖 demo 数据
        if 'demo' in content.lower():
            self.warnings.append({
                'file': file_path.name,
                'type': 'TEST_DEMO_DEPENDENCY',
                'message': '测试可能依赖 demo 数据',
                'severity': 'MEDIUM',
                'suggestion': '使用 setUpClass 自建测试数据'
            })
        
        # 2. 检查 cr.commit()
        if 'cr.commit()' in content:
            self.errors.append({
                'file': file_path.name,
                'type': 'TEST_CR_COMMIT',
                'message': '测试中使用 cr.commit()',
                'severity': 'HIGH',
                'suggestion': '测试禁止使用 cr.commit()'
            })
        
        # 3. 检查 time.sleep()
        if 'time.sleep()' in content:
            self.optimizations.append({
                'file': file_path.name,
                'type': 'TEST_TIME_SLEEP',
                'message': '使用 time.sleep()',
                'severity': 'LOW',
                'suggestion': '使用 freezegun.freeze_time 替代'
            })
    
    def check_xml_files(self):
        """检查 XML 文件"""
        
        views_dir = self.module_path / 'views'
        security_dir = self.module_path / 'security'
        
        # 检查视图文件
        if views_dir.exists():
            for xml_file in views_dir.glob('*.xml'):
                self._check_xml_file(xml_file, 'view')
        
        # 检查安全文件
        if security_dir.exists():
            for xml_file in security_dir.glob('*.xml'):
                self._check_xml_file(xml_file, 'security')
    
    def _check_xml_file(self, file_path: Path, file_type: str):
        """检查 XML 文件"""
        
        content = file_path.read_text()
        
        # 1. 检查 Odoo 19 语法
        if '<tree>' in content:
            self.errors.append({
                'file': file_path.name,
                'type': 'XML_ODOO16_TREE',
                'message': '使用了 Odoo 16 的 <tree> 标签',
                'severity': 'HIGH',
                'suggestion': '替换为 <list>'
            })
        
        if 'view_mode="tree' in content:
            self.errors.append({
                'file': file_path.name,
                'type': 'XML_ODOO16_VIEW_MODE',
                'message': 'view_mode 包含 "tree"',
                'severity': 'HIGH',
                'suggestion': '替换为 "list"'
            })
        
        if 't-name="kanban-box"' in content:
            self.errors.append({
                'file': file_path.name,
                'type': 'XML_ODOO16_KANBAN',
                'message': '使用了旧式 kanban-box 模板',
                'severity': 'HIGH',
                'suggestion': '替换为 t-name="card"'
            })
        
        # 2. 检查 attrs/states（应使用 invisible）
        if 'attrs=' in content or 'states=' in content:
            self.warnings.append({
                'file': file_path.name,
                'type': 'XML_OLD_ATTRS',
                'message': '使用了 attrs 或 states',
                'severity': 'MEDIUM',
                'suggestion': '使用 invisible="state != \'draft\'" 等'
            })
        
        # 3. 检查 action/menu 顺序
        if file_type == 'view':
            # 简化检查：确保 menu 在 action 后面
            action_pos = content.find('<record id="action_')
            menu_pos = content.find('<menuitem')
            
            if action_pos > 0 and menu_pos > 0 and action_pos > menu_pos:
                self.errors.append({
                    'file': file_path.name,
                    'type': 'XML_ORDER_ACTION_MENU',
                    'message': 'action 应在 menuitem 之前',
                    'severity': 'HIGH',
                    'suggestion': '调整 XML 顺序'
                })
    
    def generate_report(self) -> Dict:
        """生成质量报告"""
        
        return {
            'summary': {
                'total_checks': len(self.checks),
                'total_warnings': len(self.warnings),
                'total_errors': len(self.errors),
                'total_optimizations': len(self.optimizations),
                'high_severity': len([e for e in self.errors if e['severity'] == 'HIGH'])
            },
            'errors': self.errors,
            'warnings': self.warnings,
            'optimizations': self.optimizations,
            'timestamp': datetime.now().isoformat(),
            'module': self.module_path.name
        }
    
    def run_all_checks(self):
        """执行所有检查"""
        
        print("🔍 代码质量检查")
        print("=" * 60)
        print(f"模块: {self.module_path.name}")
        print()
        
        # Python 文件检查
        print("【Python 代码检查】")
        self.run_pylint_odoo()
        
        # XML 文件检查
        print("【XML 视图检查】")
        self.check_xml_files()
        
        # 生成报告
        report = self.generate_report()
        
        print()
        print("【检查结果】")
        print(f"🔴 高危错误: {report['summary']['high_severity']}")
        print(f"⚠️  一般错误: {report['summary']['total_errors'] - report['summary']['high_severity']}")
        print(f"⚠️  警告: {report['summary']['total_warnings']}")
        print(f"💡 优化建议: {report['summary']['total_optimizations']}")
        print()
        
        # 显示详细结果
        if report['errors']:
            print("【🔴 错误详情】")
            for error in report['errors']:
                if error['severity'] == 'HIGH':
                    print(f"  {error['file']}")
                    print(f"    类型: {error['type']}")
                    print(f"    问题: {error['message']}")
                    print(f"    建议: {error['suggestion']}")
                    print()
        
        if report['warnings']:
            print("【⚠️ 警告详情】")
            for warning in report['warnings'][:5]:  # 限制显示前5个
                if 'file' in warning:
                    print(f"  {warning['file']}")
                else:
                    print(f"  系统警告")
                print(f"    问题: {warning['message']}")
                print(f"    建议: {warning['suggestion']}")
                print()
        
        if report['optimizations']:
            print("【💡 优化建议】")
            for opt in report['optimizations'][:5]:
                print(f"  {opt['file']}")
                print(f"    建议: {opt['message']}")
                print()
        
        if not any([report['errors'], report['warnings'], report['optimizations']]):
            print("  ✅ 代码质量检查通过")
        
        return report

def main():
    if len(sys.argv) < 2:
        print("用法: code-quality-checker.py <module_path> [output_file]")
        print("示例: code-quality-checker.py /opt/odoo-dev/odoo19_custom_addons/demo")
        sys.exit(1)
    
    module_path = sys.argv[1]
    output_file = sys.argv[2] if len(sys.argv) > 2 else '/tmp/quality_report.json'
    
    if not Path(module_path).exists():
        print(f"错误: 路径不存在 {module_path}")
        sys.exit(1)
    
    checker = CodeQualityChecker(module_path)
    report = checker.run_all_checks()
    
    # 保存报告
    with open(output_file, 'w') as f:
        json.dump(report, f, indent=2, ensure_ascii=False)
    
    print(f"详细报告已保存: {output_file}")
    
    # 返回状态码
    if report['summary']['high_severity'] > 0:
        print("❌ 存在高危错误，必须修复")
        sys.exit(1)
    elif report['summary']['total_errors'] > 0:
        print("⚠️  存在错误，建议修复")
        sys.exit(0)
    else:
        print("✅ 质量检查通过")
        sys.exit(0)

if __name__ == '__main__':
    main()