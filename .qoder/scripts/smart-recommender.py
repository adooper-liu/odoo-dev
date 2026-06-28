#!/opt/odoo-dev/.venv/bin/python
"""
Odoo 19 智能推荐系统
用途：基于历史经验提供标准方案推荐
"""

import json
import sys
import re
from pathlib import Path
from typing import Dict, List, Optional
from datetime import datetime

class SmartRecommender:
    """智能推荐器"""
    
    def __init__(self):
        # 需求模式库（基于常见场景）
        self.pattern_library = {
            '状态管理': {
                'keywords': ['状态', '状态机', '流程', '审批', 'draft', 'done'],
                'patterns': [
                    {
                        'name': '标准状态机（推荐）',
                        'fields': ['state = Selection draft/done/cancel'],
                        'features': ['header statusbar', '按钮控制', '按状态限制编辑'],
                        'example': 'demo_task.py',
                        'score': 95
                    },
                    {
                        'name': '简化状态',
                        'fields': ['active = Boolean'],
                        'features': ['仅启用/禁用'],
                        'score': 70
                    },
                    {
                        'name': '完整生命周期',
                        'fields': ['state + date_start + date_end'],
                        'features': ['完整 Trac workflow'],
                        'score': 85
                    }
                ]
            },
            '任务管理': {
                'keywords': ['任务', 'project', 'todo', '任务列表', '分配'],
                'patterns': [
                    {
                        'name': '标准任务模型',
                        'fields': [
                            'name (Char)',
                            'description (Text)',
                            'user_id (Many2one res.users)',
                            'date_deadline (Date)',
                            'state (Selection)',
                            'priority (Selection)'
                        ],
                        'features': ['看板视图', '日历视图', '优先级排序'],
                        'example': 'project.task',
                        'score': 90
                    },
                    {
                        'name': '简单待办',
                        'fields': ['name', 'is_done (Boolean)'],
                        'features': ['仅清单'],
                        'score': 60
                    }
                ]
            },
            '产品管理': {
                'keywords': ['产品', 'product', '商品', '库存', '价格'],
                'patterns': [
                    {
                        'name': '扩展 product.product',
                        'fields': ['继承 product.product'],
                        'features': ['利用现有字段', 'product.name/image/price'],
                        'score': 85
                    },
                    {
                        'name': '自定义产品模型',
                        'fields': ['name', 'price', 'sku', 'category_id'],
                        'features': ['独立产品体系'],
                        'score': 75
                    }
                ]
            },
            '客户管理': {
                'keywords': ['客户', 'partner', '联系人', 'CRM'],
                'patterns': [
                    {
                        'name': '扩展 res.partner',
                        'fields': ['继承 res.partner'],
                        'features': ['利用 Odoo 核心 partner', 'name/phone/email'],
                        'score': 90
                    },
                    {
                        'name': '独立客户模型',
                        'fields': ['name', 'contact_info'],
                        'features': ['简单客户列表'],
                        'score': 60
                    }
                ]
            },
            '订单系统': {
                'keywords': ['订单', 'order', '销售', '购买', '明细'],
                'patterns': [
                    {
                        'name': '标准订单模型（推荐）',
                        'fields': [
                            '主表: name, partner_id, date_order, state, total_amount',
                            '明细: product_id, quantity, price_unit, subtotal'
                        ],
                        'features': ['One2many 关系', '自动计算', '状态流转'],
                        'example': 'sale.order',
                        'score': 95
                    },
                    {
                        'name': '简化订单',
                        'fields': ['name, items (Text)', '仅记录'],
                        'score': 50
                    }
                ]
            },
            '权限管理': {
                'keywords': ['权限', '安全', '访问', 'ACL', 'rule'],
                'patterns': [
                    {
                        'name': '标准用户/管理员分层',
                        'fields': ['User: CRUD（无删除）', 'Manager: 全权限'],
                        'features': ['privilege + groups + ACL + ir.rule'],
                        'score': 95
                    },
                    {
                        'name': '仅管理员',
                        'fields': ['所有权限'],
                        'features': ['无分层'],
                        'score': 60
                    }
                ]
            },
            '审批流程': {
                'keywords': ['审批', 'approval', 'approve', 'reject'],
                'patterns': [
                    {
                        'name': '标准审批流程',
                        'fields': ['state: draft/pending/approved/rejected'],
                        'features': ['多级审批', '审批记录', '邮件通知'],
                        'score': 90
                    },
                    {
                        'name': '简单确认',
                        'fields': ['state: draft/confirmed'],
                        'features': ['一键确认'],
                        'score': 70
                    }
                ]
            },
            '报表统计': {
                'keywords': ['报表', 'report', '统计', 'PDF', '导出'],
                'patterns': [
                    {
                        'name': 'QWeb PDF 报表',
                        'fields': ['ir.actions.report + QWeb template'],
                        'features': ['PDF 导出', '专业布局'],
                        'example': 'account.invoice',
                        'score': 90
                    },
                    {
                        'name': '简单统计',
                        'fields': ['read_group() 查询'],
                        'features': ['前端图表'],
                        'score': 75
                    }
                ]
            },
            '附件管理': {
                'keywords': ['附件', '文件', 'upload', 'document'],
                'patterns': [
                    {
                        'name': '继承 ir.attachment',
                        'fields': ['继承 ir.attachment'],
                        'features': ['利用 Odoo 核心', '自动权限'],
                        'score': 85
                    },
                    {
                        'name': '自定义附件模型',
                        'fields': ['name, file (Binary)'],
                        'features': ['简单文件'],
                        'score': 70
                    }
                ]
            }
        }
        
        # 历史经验库（模拟）
        self.experience_db = []
    
    def analyze_user_requirement(self, requirement_text: str):
        """分析用户需求文本"""
        
        # 匹配关键词
        matched_categories = []
        
        for category, data in self.pattern_library.items():
            keywords = data['keywords']
            
            # 检查关键词匹配
            match_count = sum(1 for kw in keywords if kw.lower() in requirement_text.lower())
            
            if match_count > 0:
                matched_categories.append({
                    'category': category,
                    'match_score': match_count / len(keywords),
                    'patterns': data['patterns']
                })
        
        # 按匹配度排序
        matched_categories.sort(key=lambda x: x['match_score'], reverse=True)
        
        return matched_categories
    
    def generate_recommendation(self, requirement_text: str, max_suggestions: int = 3):
        """生成推荐方案"""
        
        matched_categories = self.analyze_user_requirement(requirement_text)
        
        if not matched_categories:
            return {
                'status': 'NO_MATCH',
                'message': '未找到匹配的场景模式',
                'suggestion': '请更详细描述需求，或提供具体功能点'
            }
        
        recommendations = []
        
        for category_data in matched_categories[:max_suggestions]:
            # 选择最高分的 pattern
            best_pattern = max(category_data['patterns'], key=lambda x: x['score'])
            
            recommendations.append({
                'category': category_data['category'],
                'match_score': category_data['match_score'],
                'recommended_pattern': best_pattern['name'],
                'fields': best_pattern['fields'],
                'features': best_pattern.get('features', []),
                'example': best_pattern.get('example', '无'),
                'score': best_pattern['score'],
                'reason': f"匹配关键词 {category_data['match_score']*100:.0f}%，推荐度 {best_pattern['score']}%"
            })
        
        return {
            'status': 'SUCCESS',
            'matched_categories': len(matched_categories),
            'recommendations': recommendations,
            'timestamp': datetime.now().isoformat()
        }
    
    def provide_implementation_guide(self, pattern_name: str):
        """提供实现指导"""
        
        # 找到对应的 pattern
        for category, data in self.pattern_library.items():
            for pattern in data['patterns']:
                if pattern['name'] == pattern_name:
                    return {
                        'pattern': pattern,
                        'implementation_steps': self._generate_steps(pattern),
                        'code_templates': self._generate_templates(pattern),
                        'best_practices': self._get_best_practices(pattern)
                    }
        
        return None
    
    def _generate_steps(self, pattern: Dict) -> List[str]:
        """生成实现步骤"""
        
        steps = []
        
        # 通用步骤
        steps.append("1. 创建模型类（models/xxx.py）")
        steps.append("2. 定义字段（按 Odoo 规范顺序）")
        steps.append("3. 添加计算方法（如有）")
        steps.append("4. 添加约束方法（如有）")
        steps.append("5. 添加状态管理（如有）")
        steps.append("6. 创建视图（views/xxx_views.xml）")
        steps.append("7. 配置安全（security/）")
        steps.append("8. 注册模型（models/__init__.py）")
        steps.append("9. 更新 manifest")
        steps.append("10. 安装模块测试")
        
        # 特殊步骤
        if 'state' in str(pattern['fields']):
            steps.insert(5, "添加状态流转按钮（action_*）")
            steps.insert(6, "配置状态权限限制")
        
        if 'Many2one' in str(pattern['fields']):
            steps.append("配置 Many2one 字段 index=True")
        
        if pattern.get('example'):
            steps.append(f"参考示例：{pattern['example']}")
        
        return steps
    
    def _generate_templates(self, pattern: Dict) -> Dict:
        """生成代码模板"""
        
        templates = {}
        
        # 状态机模板
        if 'state' in str(pattern['fields']):
            templates['state_field'] = """
state = fields.Selection([
    ('draft', '草稿'),
    ('confirmed', '已确认'),
    ('done', '完成'),
    ('cancel', '取消'),
], string='状态', default='draft', tracking=True)

def action_confirm(self):
    self.ensure_one()
    self.state = 'confirmed'

def action_done(self):
    self.ensure_one()
    self.state = 'done'
"""
        
        # Many2one 模板
        if 'Many2one' in str(pattern['fields']):
            templates['many2one'] = """
user_id = fields.Many2one(
    'res.users',
    string='负责人',
    default=lambda self: self.env.user,
    index=True  # 高频查询必须加索引
)
"""
        
        # 计算字段模板
        if 'One2many' in str(pattern['fields']) or 'total' in str(pattern['fields']):
            templates['compute'] = """
total_amount = fields.Float(
    compute='_compute_total',
    store=True,
    string='总计'
)

@api.depends('line_ids.price_unit', 'line_ids.quantity')
def _compute_total(self):
    for record in self:
        total = sum(line.price_unit * line.quantity for line in record.line_ids)
        record.total_amount = total
"""
        
        return templates
    
    def _get_best_practices(self, pattern: Dict) -> List[str]:
        """获取最佳实践"""
        
        practices = []
        
        practices.append("✓ 字段命名使用 snake_case")
        practices.append("✓ Many2one 字段必须 index=True")
        practices.append("✓ computed 字段在 list 显示需 store=True")
        practices.append("✓ 避免在 onchange 中承载业务逻辑")
        practices.append("✓ 状态字段必须 tracking=True（审计追踪）")
        
        if 'state' in str(pattern['fields']):
            practices.append("✓ 状态按钮使用 action_ 前缀")
            practices.append("✓ header 显示 statusbar")
            practices.append("✓ 按状态控制 readonly/invisible")
        
        if 'Many2one' in str(pattern['fields']):
            practices.append("✓ Many2one 使用 index=True")
            practices.append("✓ 考虑默认值（current user）")
        
        return practices
    
    def create_recommendation_report(self, requirement: str):
        """创建推荐报告"""
        
        result = self.generate_recommendation(requirement)
        
        if result['status'] == 'NO_MATCH':
            print("⚠️  未找到匹配方案")
            print(result['message'])
            return result
        
        print("🤖 智能推荐系统")
        print("=" * 60)
        print(f"需求: {requirement}")
        print(f"匹配场景: {result['matched_categories']} 个")
        print()
        
        for idx, rec in enumerate(result['recommendations'], 1):
            print(f"【方案 {idx}】{rec['recommended_pattern']}")
            print(f"  场景: {rec['category']}")
            print(f"  匹配度: {rec['match_score']*100:.0f}%")
            print(f"  推荐度: {rec['score']}%")
            print(f"  原因: {rec['reason']}")
            print()
            
            print(f"  【字段配置】")
            for field in rec['fields']:
                print(f"    - {field}")
            print()
            
            print(f"  【核心特性】")
            for feature in rec['features']:
                print(f"    ✓ {feature}")
            print()
            
            if rec['example']:
                print(f"  【参考示例】{rec['example']}")
            print()
        
        # 详细实现指导
        if result['recommendations']:
            best_rec = result['recommendations'][0]
            guide = self.provide_implementation_guide(best_rec['recommended_pattern'])
            
            if guide:
                print("【实现指导】")
                for step in guide['implementation_steps']:
                    print(f"  {step}")
                print()
                
                if guide['best_practices']:
                    print("【最佳实践】")
                    for practice in guide['best_practices']:
                        print(f"  {practice}")
                print()
                
                if guide['code_templates']:
                    print("【代码模板】")
                    for name, template in guide['code_templates'].items():
                        print(f"  {name}:")
                        print(template)
        
        return result

def main():
    if len(sys.argv) < 2:
        # 交互式模式
        print("🤖 Odoo 19 智能推荐系统")
        print("=" * 60)
        print("请描述您的需求，系统将推荐最佳方案")
        print("示例：")
        print("  - 我需要一个任务管理系统")
        print("  - 我想实现订单审批流程")
        print("  - 需要添加状态字段")
        print()
        
        recommender = SmartRecommender()
        
        while True:
            try:
                requirement = input("\n请输入需求（输入 'exit' 退出）：").strip()
                
                if requirement.lower() == 'exit':
                    print("谢谢使用！")
                    break
                
                if not requirement:
                    print("请输入有效需求")
                    continue
                
                recommender.create_recommendation_report(requirement)
                
            except KeyboardInterrupt:
                print("\n谢谢使用！")
                break
    else:
        # 命令行模式
        requirement = sys.argv[1]
        output_file = sys.argv[2] if len(sys.argv) > 2 else '/tmp/recommendation.json'
        
        recommender = SmartRecommender()
        result = recommender.create_recommendation_report(requirement)
        
        # 保存报告
        with open(output_file, 'w') as f:
            json.dump(result, f, indent=2, ensure_ascii=False)
        
        print(f"推荐报告已保存: {output_file}")

if __name__ == '__main__':
    main()