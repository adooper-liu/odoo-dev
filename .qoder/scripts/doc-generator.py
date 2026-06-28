#!/opt/odoo-dev/.venv/bin/python
"""
Odoo 19 文档自动生成器
用途：代码生成后自动生成 README 和 API 文档
"""

import json
import sys
import re
from pathlib import Path
from datetime import datetime
from typing import Dict, List

class DocGenerator:
    """文档生成器"""
    
    def __init__(self, module_path: str):
        self.module_path = Path(module_path)
        self.module_name = self.module_path.name
        
        # 文档模板
        self.readme_template = """# {module_name}

> {description}

## 📋 概述

{overview}

## 🚀 安装

### 依赖模块
{dependencies}

### 安装命令
```bash
# 安装模块
./odoo-bin -c odoo19-dev.conf -i {module_name} -d <数据库名>

# 升级模块
./odoo-bin -c odoo19-dev.conf -u {module_name} -d <数据库名>
```

## 📦 模块结构

```
{module_name}/
{module_structure}
```

## 📐 数据模型

{models_documentation}

## 🎨 视图说明

{views_documentation}

## 🔒 权限说明

{security_documentation}

## 🧪 测试

### 测试文件
{test_files}

### 运行测试
```bash
./odoo-bin -c odoo19-dev.conf -u {module_name} --test-enable --test-tags /{module_name} -d <数据库名>
```

## 📝 更新日志

| 版本 | 日期 | 更新内容 |
|------|------|---------|
| 19.0.1.0.0 | {today} | 初始版本 |

## 📄 许可证

LGPL-3
"""
    
    def generate_readme(self) -> str:
        """生成 README.md"""
        
        # 获取模块信息
        manifest = self._parse_manifest()
        models = self._parse_models()
        views = self._parse_views()
        security = self._parse_security()
        
        # 填充模板
        readme = self.readme_template.format(
            module_name=self.module_name,
            description=manifest.get('description', 'Odoo 19 自定义模块'),
            overview=manifest.get('description', '暂无概述'),
            dependencies=', '.join(manifest.get('depends', ['base'])),
            module_structure=self._generate_module_structure(),
            models_documentation=self._generate_models_docs(models),
            views_documentation=self._generate_views_docs(views),
            security_documentation=self._generate_security_docs(security),
            test_files=self._generate_test_files(),
            today=datetime.now().strftime('%Y-%m-%d')
        )
        
        return readme
    
    def _parse_manifest(self) -> Dict:
        """解析 __manifest__.py"""
        
        manifest_path = self.module_path / '__manifest__.py'
        
        if not manifest_path.exists():
            return {}
        
        content = manifest_path.read_text()
        
        # 简单解析（实际环境可用 ast）
        manifest = {}
        
        # 获取 name
        match = re.search(r"'name'\s*:\s*['\"]([^'\"]+)['\"]", content)
        if match:
            manifest['name'] = match.group(1)
        
        # 获取 version
        match = re.search(r"'version'\s*:\s*['\"]([^'\"]+)['\"]", content)
        if match:
            manifest['version'] = match.group(1)
        
        # 获取 depends
        match = re.search(r"'depends'\s*:\s*\[([^\]]+)\]", content)
        if match:
            depends_str = match.group(1)
            manifest['depends'] = [d.strip("', ") for d in depends_str.split(',')]
        
        # 获取 description
        match = re.search(r"'description'\s*:\s*['\"\"\"]([^'\"]+)['\"\"\"]", content, re.DOTALL)
        if match:
            manifest['description'] = match.group(1).strip()
        
        return manifest
    
    def _parse_models(self) -> List[Dict]:
        """解析模型文件"""
        
        models_dir = self.module_path / 'models'
        
        if not models_dir.exists():
            return []
        
        models = []
        
        for py_file in models_dir.glob('*.py'):
            if py_file.name == '__init__.py':
                continue
            
            model_info = self._parse_single_model(py_file)
            if model_info:
                models.append(model_info)
        
        return models
    
    def _parse_single_model(self, file_path: Path) -> Dict:
        """解析单个模型文件"""
        
        content = file_path.read_text()
        
        model_info = {
            'name': '',
            '_name': '',
            '_description': '',
            'fields': [],
            'methods': [],
            'file': file_path.name
        }
        
        # 获取 _name
        match = re.search(r"_name\s*=\s*['\"]([^'\"]+)['\"]", content)
        if match:
            model_info['_name'] = match.group(1)
            model_info['name'] = match.group(1).split('.')[-1]
        
        # 获取 _description
        match = re.search(r"_description\s*=\s*['\"]([^'\"]+)['\"]", content)
        if match:
            model_info['_description'] = match.group(1)
        
        # 获取字段
        field_pattern = r'(\w+)\s*=\s*fields\.\w+\('
        fields = re.findall(field_pattern, content)
        model_info['fields'] = fields
        
        # 获取方法
        method_pattern = r'\n\s*def (\w+)\(self'
        methods = re.findall(method_pattern, content)
        # 排除私有方法
        model_info['methods'] = [m for m in methods if not m.startswith('_')]
        
        return model_info
    
    def _parse_views(self) -> List[Dict]:
        """解析视图文件"""
        
        views_dir = self.module_path / 'views'
        
        if not views_dir.exists():
            return []
        
        views = []
        
        for xml_file in views_dir.glob('*.xml'):
            content = xml_file.read_text()
            
            # 查找 view 定义
            view_pattern = r"<record[^>]*model=\"ir\.ui\.view\"[^>]*>"
            view_matches = re.findall(view_pattern, content)
            
            for match in view_matches:
                view_info = {}
                
                # 获取 id
                id_match = re.search(r"id=\"([^\"]+)\"", match)
                if id_match:
                    view_info['id'] = id_match.group(1)
                
                views.append(view_info)
        
        return views
    
    def _parse_security(self) -> Dict:
        """解析安全配置"""
        
        security_dir = self.module_path / 'security'
        
        if not security_dir.exists():
            return {}
        
        security_info = {
            'acls': [],
            'groups': [],
            'rules': []
        }
        
        # 解析 ACL CSV
        acl_file = security_dir / 'ir.model.access.csv'
        if acl_file.exists():
            content = acl_file.read_text()
            lines = content.strip().split('\n')[1:]  # 跳过表头
            for line in lines:
                if line.strip():
                    parts = line.split(',')
                    if len(parts) >= 4:
                        security_info['acls'].append({
                            'name': parts[1].strip('"'),
                            'model': parts[2].strip('"'),
                            'group': parts[3].strip('"'),
                            'perm_read': parts[4].strip('"') if len(parts) > 4 else '0',
                            'perm_write': parts[5].strip('"') if len(parts) > 5 else '0',
                            'perm_create': parts[6].strip('"') if len(parts) > 6 else '0',
                            'perm_unlink': parts[7].strip('"') if len(parts) > 7 else '0'
                        })
        
        # 解析 groups XML
        for xml_file in security_dir.glob('*groups*.xml'):
            content = xml_file.read_text()
            group_pattern = r"<record[^>]*model=\"res\.groups\"[^>]*>"
            groups = re.findall(group_pattern, content)
            security_info['groups'] = [g for g in groups]
        
        # 解析 rules XML
        for xml_file in security_dir.glob('*security*.xml'):
            content = xml_file.read_text()
            rule_pattern = r"<record[^>]*model=\"ir\.rule\"[^>]*>"
            rules = re.findall(rule_pattern, content)
            security_info['rules'] = [r for r in rules]
        
        return security_info
    
    def _generate_module_structure(self) -> str:
        """生成模块结构树"""
        
        structure = []
        
        if (self.module_path / '__init__.py').exists():
            structure.append('├── __init__.py')
        
        if (self.module_path / '__manifest__.py').exists():
            structure.append('├── __manifest__.py')
        
        if (self.module_path / 'models').exists():
            structure.append('├── models/')
            for f in (self.module_path / 'models').glob('*.py'):
                structure.append(f'│   └── {f.name}')
        
        if (self.module_path / 'views').exists():
            structure.append('├── views/')
            for f in (self.module_path / 'views').glob('*.xml'):
                structure.append(f'│   └── {f.name}')
        
        if (self.module_path / 'security').exists():
            structure.append('├── security/')
            for f in (self.module_path / 'security').glob('*'):
                structure.append(f'│   └── {f.name}')
        
        if (self.module_path / 'data').exists():
            structure.append('├── data/')
        
        if (self.module_path / 'demo').exists():
            structure.append('├── demo/')
        
        if (self.module_path / 'tests').exists():
            structure.append('├── tests/')
        
        if (self.module_path / 'static').exists():
            structure.append('└── static/')
        
        return '\n'.join(structure)
    
    def _generate_models_docs(self, models: List[Dict]) -> str:
        """生成模型文档"""
        
        if not models:
            return "暂无模型"
        
        docs = []
        
        for model in models:
            doc = f"### {model['_name']}\n\n"
            doc += f"{model['_description']}\n\n"
            
            if model['fields']:
                doc += "**字段：**\n"
                doc += ", ".join(model['fields']) + "\n\n"
            
            if model['methods']:
                doc += "**方法：**\n"
                for method in model['methods']:
                    doc += f"- `{method}`\n"
            
            docs.append(doc)
        
        return '\n'.join(docs)
    
    def _generate_views_docs(self, views: List[Dict]) -> str:
        """生成视图文档"""
        
        if not views:
            return "暂无视图"
        
        docs = []
        
        for view in views:
            docs.append(f"- {view.get('id', '未知')}")
        
        return '\n'.join(docs)
    
    def _generate_security_docs(self, security: Dict) -> str:
        """生成安全文档"""
        
        docs = []
        
        if security['acls']:
            docs.append("### 访问权限\n")
            for acl in security['acls']:
                perms = []
                if acl['perm_read'] == '1':
                    perms.append('读')
                if acl['perm_write'] == '1':
                    perms.append('写')
                if acl['perm_create'] == '1':
                    perms.append('创建')
                if acl['perm_unlink'] == '1':
                    perms.append('删除')
                
                docs.append(f"- {acl['name']}: {', '.join(perms)}")
        
        if security['groups']:
            docs.append(f"\n### 用户组\n共 {len(security['groups'])} 个组")
        
        if security['rules']:
            docs.append(f"\n### 记录规则\n共 {len(security['rules'])} 条规则")
        
        return '\n'.join(docs)
    
    def _generate_test_files(self) -> str:
        """生成测试文件列表"""
        
        tests_dir = self.module_path / 'tests'
        
        if not tests_dir.exists():
            return "暂无测试文件"
        
        test_files = []
        
        for f in tests_dir.glob('*.py'):
            if f.name != '__init__.py':
                test_files.append(f"- `{f.name}`")
        
        return '\n'.join(test_files)
    
    def generate_api_doc(self) -> str:
        """生成 API 文档"""
        
        models = self._parse_models()
        
        api_doc = f"""# {self.module_name} API 文档

> 自动生成的 API 参考文档

## 📐 模型列表

"""
        
        for model in models:
            api_doc += f"### {model['_name']}\n\n"
            api_doc += f"**描述：** {model['_description']}\n\n"
            
            if model['fields']:
                api_doc += "**字段列表：**\n"
                api_doc += "| 字段名 | 类型 |\n"
                api_doc += "|--------|------|\n"
                
                for field in model['fields']:
                    api_doc += f"| {field} | 待确定 |\n"
                
                api_doc += "\n"
            
            if model['methods']:
                api_doc += "**方法列表：**\n"
                
                for method in model['methods']:
                    api_doc += f"- `{method}()` - 待文档化\n"
                
                api_doc += "\n"
        
        return api_doc
    
    def save_docs(self):
        """保存文档到文件"""
        
        readme = self.generate_readme()
        api_doc = self.generate_api_doc()
        
        # 保存 README.md
        readme_path = self.module_path / 'README.md'
        readme_path.write_text(readme)
        
        # 保存 API 文档
        api_doc_path = self.module_path / 'API_REFERENCE.md'
        api_doc_path.write_text(api_doc)
        
        print(f"📄 README.md 已生成: {readme_path}")
        print(f"📄 API_REFERENCE.md 已生成: {api_doc_path}")
        
        return {'readme': readme_path, 'api': api_doc_path}
    
    def run(self):
        """运行生成器"""
        
        print(f"📝 文档生成器 - {self.module_name}")
        print("=" * 60)
        print()
        
        print("【生成内容】")
        print("✓ README.md")
        print("✓ API_REFERENCE.md")
        print()
        
        files = self.save_docs()
        
        print("\n【生成结果】")
        for doc_type, path in files.items():
            print(f"✓ {doc_type}: {path}")
        
        print("\n【下一步】")
        print("1. 查看并完善 README.md")
        print("2. 更新 API_REFERENCE.md 的方法描述")
        print("3. 添加使用示例")
        
        return files

def main():
    if len(sys.argv) < 2:
        print("用法: doc-generator.py <module_path>")
        print("示例: doc-generator.py /opt/odoo-dev/odoo19_custom_addons/demo")
        sys.exit(1)
    
    module_path = sys.argv[1]
    
    generator = DocGenerator(module_path)
    generator.run()

if __name__ == '__main__':
    main()