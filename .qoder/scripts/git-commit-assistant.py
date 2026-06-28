#!/opt/odoo-dev/.venv/bin/python
"""
Odoo 19 Git Commit 规范助手
用途：自动生成符合规范的 commit 消息
"""

import subprocess
import sys
import re
from pathlib import Path
from typing import List, Dict
from datetime import datetime

class GitCommitAssistant:
    """Git Commit 助手"""
    
    def __init__(self, module_path: str = None):
        self.module_path = module_path
        self.change_types = {
            'feat': '新功能',
            'fix': 'Bug 修复',
            'docs': '文档更新',
            'style': '代码格式（不影响逻辑）',
            'refactor': '重构（不改变功能）',
            'perf': '性能优化',
            'test': '测试更新',
            'build': '构建/依赖更新',
            'ci': 'CI/CD 配置',
            'chore': '杂项',
            'revert': '回滚'
        }
        
        self.odoo_change_patterns = {
            'models': ['models/', '.py'],
            'views': ['views/', '.xml'],
            'security': ['security/', '.csv', '_groups.xml'],
            'data': ['data/', '.xml'],
            'demo': ['demo/', '.xml'],
            'tests': ['tests/', '_test.py'],
            'controllers': ['controllers/', '.py'],
            'static': ['static/', '.js', '.css', '.scss'],
            'wizard': ['wizard/', '.py'],
            'report': ['report/', '.xml']
        }
    
    def get_git_status(self) -> List[str]:
        """获取 Git 状态"""
        
        try:
            result = subprocess.run(
                ['git', 'status', '--short'],
                capture_output=True,
                text=True,
                cwd=self.module_path
            )
            
            if result.returncode != 0:
                return []
            
            return result.stdout.strip().split('\n')
        except Exception as e:
            print(f"获取 Git 状态失败: {e}")
            return []
    
    def get_git_diff(self) -> str:
        """获取 Git diff"""
        
        try:
            result = subprocess.run(
                ['git', 'diff', '--stat'],
                capture_output=True,
                text=True,
                cwd=self.module_path
            )
            
            return result.stdout.strip()
        except Exception as e:
            print(f"获取 Git diff 失败: {e}")
            return ""
    
    def analyze_changes(self, status_lines: List[str]) -> Dict:
        """分析变更内容"""
        
        analysis = {
            'total_files': 0,
            'added': 0,
            'modified': 0,
            'deleted': 0,
            'categories': {},
            'suggested_type': None,
            'suggested_scope': None
        }
        
        for line in status_lines:
            if not line.strip():
                continue
            
            status = line[:2].strip()
            filepath = line[3:].strip()
            
            analysis['total_files'] += 1
            
            if status.startswith('A'):
                analysis['added'] += 1
            elif status.startswith('M'):
                analysis['modified'] += 1
            elif status.startswith('D'):
                analysis['deleted'] += 1
            
            # 分类文件
            for category, patterns in self.odoo_change_patterns.items():
                if any(pattern in filepath for pattern in patterns):
                    if category not in analysis['categories']:
                        analysis['categories'][category] = []
                    analysis['categories'][category].append(filepath)
                    break
        
        # 推断 commit 类型和范围
        analysis['suggested_type'] = self._infer_type(analysis)
        analysis['suggested_scope'] = self._infer_scope(analysis)
        
        return analysis
    
    def _infer_type(self, analysis: Dict) -> str:
        """推断 commit 类型"""
        
        categories = analysis['categories']
        
        if 'tests' in categories:
            return 'test'
        
        if 'docs' in categories or any('.md' in f for files in categories.values() for f in files):
            return 'docs'
        
        if 'static' in categories and any('.js' in f or '.css' in f for f in categories.get('static', [])):
            return 'feat'
        
        if 'models' in categories:
            return 'feat'
        
        if 'views' in categories:
            return 'feat'
        
        if 'security' in categories:
            return 'feat'
        
        if analysis['added'] > 0:
            return 'feat'
        
        if analysis['modified'] > 0:
            return 'fix'
        
        return 'chore'
    
    def _infer_scope(self, analysis: Dict) -> str:
        """推断 commit 范围"""
        
        categories = analysis['categories']
        
        if 'models' in categories:
            files = categories['models']
            for f in files:
                if '/' in f:
                    return f.split('/')[0]
            return 'models'
        
        if 'views' in categories:
            return 'views'
        
        if 'security' in categories:
            return 'security'
        
        if 'tests' in categories:
            return 'tests'
        
        if 'controllers' in categories:
            return 'controllers'
        
        if 'wizard' in categories:
            return 'wizard'
        
        if 'report' in categories:
            return 'report'
        
        return ''
    
    def generate_commit_message(self, analysis: Dict, custom_message: str = "") -> str:
        """生成 commit 消息"""
        
        commit_type = analysis['suggested_type']
        scope = analysis['suggested_scope']
        change_desc = self._generate_description(analysis)
        
        if custom_message:
            change_desc = custom_message
        
        # 构建消息
        message = f"{commit_type}"
        
        if scope:
            message += f"({scope})"
        
        message += f": {change_desc}\n\n"
        
        # 添加详细描述
        if analysis['categories']:
            message += "【变更详情】\n"
            for category, files in analysis['categories'].items():
                message += f"- {category}: {len(files)} 个文件\n"
        
        if analysis['added'] > 0:
            message += f"- 新增: {analysis['added']} 个文件\n"
        if analysis['modified'] > 0:
            message += f"- 修改: {analysis['modified']} 个文件\n"
        if analysis['deleted'] > 0:
            message += f"- 删除: {analysis['deleted']} 个文件\n"
        
        # 添加引用（如有 Ticket 号可手动添加）
        # message += "\nRefs: #{ticket_number}\n"
        
        return message
    
    def _generate_description(self, analysis: Dict) -> str:
        """生成变更描述"""
        
        categories = analysis['categories']
        
        descriptions = []
        
        if 'models' in categories:
            descriptions.append("添加/修改模型")
        
        if 'views' in categories:
            descriptions.append("添加/修改视图")
        
        if 'security' in categories:
            descriptions.append("更新安全配置")
        
        if 'tests' in categories:
            descriptions.append("添加/更新测试")
        
        if 'controllers' in categories:
            descriptions.append("添加/修改控制器")
        
        if 'wizard' in categories:
            descriptions.append("添加/修改向导")
        
        if 'report' in categories:
            descriptions.append("添加/修改报表")
        
        if 'static' in categories:
            descriptions.append("更新前端资源")
        
        if 'data' in categories:
            descriptions.append("更新数据文件")
        
        if 'demo' in categories:
            descriptions.append("更新演示数据")
        
        if not descriptions:
            if analysis['added'] > 0:
                descriptions.append("新增文件")
            elif analysis['modified'] > 0:
                descriptions.append("修改文件")
        
        return '，'.join(descriptions)
    
    def suggest_commit_structure(self) -> List[Dict]:
        """建议 commit 拆分方案"""
        
        status = self.get_git_status()
        analysis = self.analyze_changes(status)
        
        suggestions = []
        
        # 如果文件很多，建议拆分
        if analysis['total_files'] > 10:
            # 按类别拆分
            for category, files in analysis['categories'].items():
                if len(files) > 0:
                    cat_analysis = analysis.copy()
                    cat_analysis['categories'] = {category: files}
                    cat_analysis['total_files'] = len(files)
                    
                    message = self.generate_commit_message(cat_analysis)
                    suggestions.append({
                        'category': category,
                        'files': len(files),
                        'message': message.split('\n')[0]
                    })
        else:
            # 单个 commit
            message = self.generate_commit_message(analysis)
            suggestions.append({
                'category': 'all',
                'files': analysis['total_files'],
                'message': message.split('\n')[0]
            })
        
        return suggestions
    
    def run(self):
        """运行助手"""
        
        print("📦 Git Commit 规范助手")
        print("=" * 60)
        print()
        
        if self.module_path:
            print(f"模块路径: {self.module_path}")
            print()
        
        # 获取状态
        status = self.get_git_status()
        
        if not status:
            print("⚠️  没有检测到变更")
            return
        
        # 分析变更
        analysis = self.analyze_changes(status)
        
        print("【变更概览】")
        print(f"  总文件数: {analysis['total_files']}")
        print(f"  新增: {analysis['added']}")
        print(f"  修改: {analysis['modified']}")
        print(f"  删除: {analysis['deleted']}")
        print()
        
        print("【变更分类】")
        for category, files in analysis['categories'].items():
            print(f"  ✓ {category}: {', '.join(files)}")
        print()
        
        # 显示 diff
        diff = self.get_git_diff()
        if diff:
            print("【文件变更详情】")
            print(diff)
            print()
        
        # 建议 commit 拆分
        suggestions = self.suggest_commit_structure()
        
        print("【Commit 建议】")
        for idx, suggestion in enumerate(suggestions, 1):
            print(f"\n{idx}. {suggestion['message']}")
            print(f"   文件: {suggestion['files']} 个")
            print(f"   类型: {suggestion['category']}")
        
        print()
        print("【推荐的完整 Commit 消息】")
        full_message = self.generate_commit_message(analysis)
        print(full_message)
        
        print("【使用方法】")
        print("1. 复制上面的消息")
        print("2. 执行: git commit -m \"<消息>\"")
        print("3. 如需修改，输入自定义描述")
        
        return full_message

def main():
    if len(sys.argv) < 2:
        print("用法: git-commit-assistant.py <module_path>")
        print("示例: git-commit-assistant.py /opt/odoo-dev/odoo19_custom_addons/demo")
        sys.exit(1)
    
    module_path = sys.argv[1]
    
    assistant = GitCommitAssistant(module_path)
    assistant.run()

if __name__ == '__main__':
    main()