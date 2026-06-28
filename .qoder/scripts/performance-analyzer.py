#!/opt/odoo19/.venv/bin/python
"""
Odoo 19 性能问题自动检测器
用途：扫描代码中的常见性能问题
"""

import re
import sys
from pathlib import Path
from typing import List, Dict, Any

class PerformanceAnalyzer:
    """性能问题分析器"""
    
    def __init__(self):
        self.issues = []
        self.warnings = []
        self.optimizations = []
    
    def scan_file(self, file_path: Path):
        """扫描单个文件"""
        
        content = file_path.read_text()
        lines = content.split('\n')
        
        # 1. N+1 查询检测
        self._detect_n1_queries(file_path, lines)
        
        # 2. 缺少索引检测
        self._detect_missing_indexes(file_path, content)
        
        # 3. computed 字段 store 检测
        self._detect_computed_store(file_path, content)
        
        # 4. search() 无 limit 检测
        self._detect_search_without_limit(file_path, lines)
        
        # 5. 循环中调用 write/search 检测
        self._detect_loop_operations(file_path, lines)
    
    def _detect_n1_queries(self, file_path: Path, lines: List[str]):
        """检测 N+1 查询问题"""
        
        for idx, line in enumerate(lines, 1):
            # 检测循环内的 search()
            if re.search(r'for\s+\w+\s+in\s+self', line):
                # 检查后续几行是否有 search/write/unlink
                for next_idx in range(idx, min(idx + 5, len(lines) + 1)):
                    next_line = lines[next_idx - 1]
                    if re.search(r'\.search\(|\.write\(|\.unlink\(', next_line):
                        self.issues.append({
                            'file': file_path.name,
                            'line': idx,
                            'type': 'N+1_QUERY',
                            'severity': 'HIGH',
                            'code': next_line.strip(),
                            'message': '循环内调用 search/write/unlink → N+1 查询',
                            'suggestion': '使用 filtered() 或批量操作，如 search([("id", "in", ids)])'
                        })
                        break
    
    def _detect_missing_indexes(self, file_path: Path, content: str):
        """检测缺少索引的字段"""
        
        # 检测 Many2one 字段
        m2o_pattern = r'(\w+)\s*=\s*fields\.Many2one\([^)]*\)'
        m2o_fields = re.findall(m2o_pattern, content)
        
        for field_name in m2o_fields:
            # 检查是否有 index=True
            field_def_pattern = rf'{field_name}\s*=\s*fields\.Many2one\([^)]*\)'
            field_def_match = re.search(field_def_pattern, content)
            
            if field_def_match and 'index=True' not in field_def_match.group(0):
                self.optimizations.append({
                    'file': file_path.name,
                    'field': field_name,
                    'type': 'MISSING_INDEX',
                    'severity': 'MEDIUM',
                    'message': f'Many2one 字段 {field_name} 缺少索引',
                    'suggestion': f'{field_name} = fields.Many2one(..., index=True)'
                })
        
        # 检测 active/state/date 字段
        for field_type in ['active', 'state', 'date']:
            pattern = rf'{field_type}\s*=\s*fields\.\w+\(.*?(?=\n\s*\w+\s*=|\Z)'
            matches = re.findall(pattern, content, re.DOTALL)
            
            for match in matches:
                if 'index=True' not in match:
                    self.optimizations.append({
                        'file': file_path.name,
                        'field': field_type,
                        'type': 'MISSING_INDEX',
                        'severity': 'MEDIUM',
                        'message': f'{field_type} 字段建议添加索引',
                        'suggestion': f'{field_type} = fields.{"Boolean" if field_type == "active" else "Selection" if field_type == "state" else "Date"}(..., index=True)'
                    })
    
    def _detect_computed_store(self, file_path: Path, content: str):
        """检测 computed 字段的 store 设置"""
        
        # 检测 computed 字段定义
        compute_pattern = r'(\w+)\s*=\s*fields\.\w+\(.*compute='
        compute_fields = re.findall(compute_pattern, content)
        
        # 检测视图文件中是否使用了这些字段（需要结合 XML 分析）
        # 这里简化处理，建议所有 compute 字段都考虑 store=True
        
        for field_name in compute_fields:
            field_def_match = re.search(rf'{field_name}\s*=\s*fields\.\w+\([^)]*compute=.*?\)', content)
            
            if field_def_match and 'store=True' not in field_def_match.group(0):
                self.warnings.append({
                    'file': file_path.name,
                    'field': field_name,
                    'type': 'COMPUTED_NO_STORE',
                    'severity': 'LOW',
                    'message': f'计算字段 {field_name} 未设置 store',
                    'suggestion': '如果在 list 视图显示，建议 store=True；否则使用 prefetch'
                })
    
    def _detect_search_without_limit(self, file_path: Path, lines: List[str]):
        """检测 search() 无 limit 的情况"""
        
        for idx, line in enumerate(lines, 1):
            if re.search(r'\.search\([^)]*\)', line):
                # 检查是否有 limit 参数
                if 'limit=' not in line:
                    self.warnings.append({
                        'file': file_path.name,
                        'line': idx,
                        'type': 'SEARCH_NO_LIMIT',
                        'severity': 'MEDIUM',
                        'code': line.strip(),
                        'message': 'search() 未设置 limit，可能全表加载',
                        'suggestion': '添加 limit 参数，如 .search(..., limit=100)'
                    })
    
    def _detect_loop_operations(self, file_path: Path, lines: List[str]):
        """检测循环中的批量操作"""
        
        for idx, line in enumerate(lines, 1):
            # 检测 for 循环开始
            if re.search(r'for\s+\w+\s+in\s+', line):
                # 检查循环体
                loop_indent = len(line) - len(line.lstrip())
                
                for next_idx in range(idx + 1, min(idx + 10, len(lines) + 1)):
                    next_line = lines[next_idx - 1]
                    next_indent = len(next_line) - len(next_line.lstrip())
                    
                    # 如果缩进减少，说明循环结束
                    if next_indent <= loop_indent and next_line.strip():
                        break
                    
                    # 检测循环内的操作
                    if re.search(r'record\.write\(|self\.write\(', next_line):
                        self.issues.append({
                            'file': file_path.name,
                            'line': next_idx,
                            'type': 'LOOP_WRITE',
                            'severity': 'HIGH',
                            'code': next_line.strip(),
                            'message': '循环内逐条 write，性能低',
                            'suggestion': '使用批量 write: self.write({...})'
                        })
    
    def analyze_directory(self, module_path: Path):
        """分析整个模块"""
        
        models_dir = module_path / 'models'
        views_dir = module_path / 'views'
        
        # 扫描模型文件
        if models_dir.exists():
            for py_file in models_dir.glob('*.py'):
                if py_file.name != '__init__.py':
                    self.scan_file(py_file)
        
        # 扫描视图文件（检查 list limit）
        if views_dir.exists():
            for xml_file in views_dir.glob('*.xml'):
                self._analyze_view_file(xml_file)
    
    def _analyze_view_file(self, xml_file: Path):
        """分析视图文件"""
        
        content = xml_file.read_text()
        
        # 检测 list 视图无 limit
        if re.search(r'<list[^>]*>', content):
            if not re.search(r'<list[^>]*limit=', content):
                self.optimizations.append({
                    'file': xml_file.name,
                    'type': 'LIST_NO_LIMIT',
                    'severity': 'MEDIUM',
                    'message': 'list 视图未设置 limit',
                    'suggestion': '<list limit="80" ...>'
                })
    
    def generate_report(self):
        """生成性能报告"""
        
        return {
            'summary': {
                'total_issues': len(self.issues),
                'total_warnings': len(self.warnings),
                'total_optimizations': len(self.optimizations),
                'high_severity': len([i for i in self.issues if i['severity'] == 'HIGH'])
            },
            'issues': self.issues,
            'warnings': self.warnings,
            'optimizations': self.optimizations
        }

def main():
    if len(sys.argv) < 2:
        print("用法: performance-analyzer.py <module_path>")
        sys.exit(1)
    
    module_path = Path(sys.argv[1])
    
    if not module_path.exists():
        print(f"错误: 路径不存在 {module_path}")
        sys.exit(1)
    
    analyzer = PerformanceAnalyzer()
    analyzer.analyze_directory(module_path)
    report = analyzer.generate_report()
    
    print("⚡ 性能分析报告")
    print("=" * 60)
    print(f"模块: {module_path.name}")
    print()
    
    print("【问题汇总】")
    print(f"  🔴 高危问题: {report['summary']['high_severity']}")
    print(f"  ⚠️  一般问题: {report['summary']['total_issues'] - report['summary']['high_severity']}")
    print(f"  💡 优化建议: {report['summary']['total_optimizations']}")
    print(f"  ⚠️  警告: {report['summary']['total_warnings']}")
    print()
    
    if report['issues']:
        print("【🔴 高危问题】")
        for issue in report['issues']:
            print(f"  {issue['file']}:{issue['line']}")
            print(f"    问题: {issue['message']}")
            print(f"    建议: {issue['suggestion']}")
            print()
    
    if report['warnings']:
        print("【⚠️ 警告】")
        for warning in report['warnings']:
            print(f"  {warning['file']}")
            print(f"    问题: {warning['message']}")
            print(f"    建议: {warning['suggestion']}")
            print()
    
    if report['optimizations']:
        print("【💡 优化建议】")
        for opt in report['optimizations']:
            print(f"  {opt['file']}")
            print(f"    建议: {opt['message']}")
            print(f"    实现: {opt['suggestion']}")
            print()
    
    if not any([report['issues'], report['warnings'], report['optimizations']]):
        print("  ✅ 未发现性能问题")
    
    # 返回状态码
    if report['summary']['high_severity'] > 0:
        print("❌ 存在高危性能问题，建议立即修复")
        sys.exit(1)
    elif report['summary']['total_issues'] > 0:
        print("⚠️  存在性能问题，建议优化")
        sys.exit(0)
    else:
        print("✅ 性能检查通过")
        sys.exit(0)

if __name__ == '__main__':
    main()