#!/opt/odoo19/.venv/bin/python
"""
Odoo 19 测试覆盖率分析器
用途：分析测试覆盖率并生成报告
"""

import json
import subprocess
import sys
from pathlib import Path
from datetime import datetime

def analyze_test_coverage(module_path):
    """分析模块的测试覆盖率"""
    
    module_dir = Path(module_path)
    tests_dir = module_dir / 'tests'
    
    if not tests_dir.exists():
        return {
            'has_tests': False,
            'coverage': 0.0,
            'message': '未找到 tests 目录'
        }
    
    # 统计测试文件
    test_files = list(tests_dir.glob('test_*.py'))
    
    # 统计模型文件
    models_dir = module_dir / 'models'
    model_files = list(models_dir.glob('*.py')) if models_dir.exists() else []
    
    # 统计方法数（简化版）
    total_methods = 0
    tested_methods = 0
    
    for model_file in model_files:
        if model_file.name == '__init__.py':
            continue
        
        content = model_file.read_text()
        # 统计 def 方法（排除私有和特殊方法）
        methods = [line for line in content.split('\n') 
                   if line.strip().startswith('def ') 
                   and not line.strip().startswith('def _')
                   and not '__init__' in line]
        total_methods += len(methods)
    
    for test_file in test_files:
        content = test_file.read_text()
        # 统计测试方法
        test_methods = [line for line in content.split('\n')
                        if line.strip().startswith('def test_')]
        tested_methods += len(test_methods)
    
    # 计算覆盖率（简化估算）
    coverage = min(100.0, (tested_methods / max(1, total_methods)) * 100)
    
    return {
        'has_tests': len(test_files) > 0,
        'test_files': len(test_files),
        'model_files': len(model_files),
        'total_methods': total_methods,
        'tested_methods': tested_methods,
        'coverage': round(coverage, 2),
        'message': f'发现 {len(test_files)} 个测试文件，覆盖 {tested_methods} 个方法'
    }

def check_test_quality(test_files):
    """检查测试质量"""
    
    issues = []
    
    for test_file in test_files:
        content = test_file.read_text()
        
        # 检查是否依赖 demo 数据
        if 'demo' in content.lower() and 'self.env' in content:
            issues.append({
                'file': test_file.name,
                'issue': '可能依赖 demo 数据',
                'severity': 'medium',
                'suggestion': '使用 setUpClass 自建测试数据'
            })
        
        # 检查是否有 cr.commit()
        if 'cr.commit()' in content:
            issues.append({
                'file': test_file.name,
                'issue': '使用了 cr.commit()',
                'severity': 'high',
                'suggestion': '测试中禁止使用 cr.commit()'
            })
        
        # 检查是否有 time.sleep()
        if 'time.sleep()' in content:
            issues.append({
                'file': test_file.name,
                'issue': '使用了 time.sleep()',
                'severity': 'medium',
                'suggestion': '使用 freezegun.freeze_time 替代'
            })
    
    return issues

def generate_report(module_path, output_file):
    """生成完整报告"""
    
    coverage_data = analyze_test_coverage(module_path)
    
    module_dir = Path(module_path)
    tests_dir = module_dir / 'tests'
    test_files = list(tests_dir.glob('test_*.py')) if tests_dir.exists() else []
    
    quality_issues = check_test_quality(test_files)
    
    report = {
        'module': module_dir.name,
        'timestamp': datetime.now().isoformat(),
        'coverage_analysis': coverage_data,
        'quality_check': {
            'total_issues': len(quality_issues),
            'issues': quality_issues
        },
        'recommendations': []
    }
    
    # 生成建议
    if not coverage_data['has_tests']:
        report['recommendations'].append('创建 tests 目录和基础测试文件')
    elif coverage_data['coverage'] < 50:
        report['recommendations'].append('测试覆盖率过低，建议补充单元测试')
    elif coverage_data['coverage'] < 80:
        report['recommendations'].append('测试覆盖率中等，建议增加边界情况测试')
    
    if len(quality_issues) > 0:
        report['recommendations'].append('修复测试质量问题')
    
    # 写入报告
    with open(output_file, 'w') as f:
        json.dump(report, f, indent=2, ensure_ascii=False)
    
    return report

def main():
    if len(sys.argv) < 2:
        print("用法: coverage-analyzer.py <module_path> [output_file]")
        sys.exit(1)
    
    module_path = sys.argv[1]
    output_file = sys.argv[2] if len(sys.argv) > 2 else '/tmp/coverage_report.json'
    
    report = generate_report(module_path, output_file)
    
    print("📊 测试覆盖率分析报告")
    print("=" * 50)
    print(f"模块: {report['module']}")
    print(f"时间: {report['timestamp']}")
    print()
    
    print("【覆盖率分析】")
    print(f"有测试: {report['coverage_analysis']['has_tests']}")
    print(f"覆盖率: {report['coverage_analysis']['coverage']}%")
    print(f"详情: {report['coverage_analysis']['message']}")
    print()
    
    print("【质量检查】")
    print(f"问题数: {report['quality_check']['total_issues']}")
    
    if report['quality_check']['issues']:
        for issue in report['quality_check']['issues']:
            print(f"  ⚠ {issue['file']}: {issue['issue']} ({issue['severity']})")
            print(f"    建议: {issue['suggestion']}")
    else:
        print("  ✓ 无质量问题")
    print()
    
    print("【改进建议】")
    for idx, rec in enumerate(report['recommendations'], 1):
        print(f"  {idx}. {rec}")
    
    print()
    print(f"详细报告已保存: {output_file}")

if __name__ == '__main__':
    main()