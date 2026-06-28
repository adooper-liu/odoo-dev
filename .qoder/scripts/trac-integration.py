#!/opt/odoo-dev/.venv/bin/python
"""
Trac Workflow 深度集成系统
用途：实现 Ticket 状态与 AI 开发流程的双向同步
"""

import configparser
import json
import sys
import re
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Optional

class TracWorkflowIntegration:
    """Trac 工作流集成器"""
    
    def __init__(self, config_file: str):
        self.config_file = config_file
        self.workflow = {}
        self.ticket_states = []
        self.transitions = {}
        self.custom_fields = {}
        
        self._parse_config()
    
    def _parse_config(self):
        """解析 Trac workflow 配置"""
        
        config = configparser.ConfigParser()
        config.read(self.config_file)
        
        # 解析 ticket-workflow
        if 'ticket-workflow' in config:
            for key, value in config['ticket-workflow'].items():
                # 解析状态转换
                if '=' in key and '.' not in key:
                    action_name = key
                    transition = value
                    
                    # 解析转换规则
                    if ' -> ' in transition:
                        from_states, to_state = transition.split(' -> ')
                        self.transitions[action_name] = {
                            'from': from_states.split(',') if ',' in from_states else [from_states],
                            'to': to_state,
                            'operations': [],
                            'permissions': '',
                            'label': ''
                        }
                    
                    # 提取所有状态
                    if transition and ' -> ' in transition:
                        states = transition.replace('<none>', '').replace('*', '').replace(' -> ', ' ')
                        for state in states.split():
                            if state and state not in self.ticket_states:
                                self.ticket_states.append(state)
        
        # 解析操作和权限
        for key, value in config['ticket-workflow'].items():
            if '.' in key:
                action_name, prop = key.split('.', 1)
                if action_name in self.transitions:
                    if prop == 'operations':
                        self.transitions[action_name]['operations'] = value.split(',')
                    elif prop == 'permissions':
                        self.transitions[action_name]['permissions'] = value
                    elif prop == 'label':
                        self.transitions[action_name]['label'] = value
        
        # 解析自定义字段
        if 'ticket-custom' in config:
            for field_name, field_type in config['ticket-custom'].items():
                if '.' not in field_name:
                    self.custom_fields[field_name] = {
                        'type': field_type.split('=')[0] if '=' in field_type else field_type,
                        'label': ''
                    }
                else:
                    field, prop = field_name.split('.', 1)
                    if field in self.custom_fields and prop == 'label':
                        self.custom_fields[field]['label'] = value
    
    def get_workflow_diagram(self):
        """生成工作流 Mermaid 图"""
        
        diagram = "```mermaid\ngraph TD\n"
        
        for action, trans in self.transitions.items():
            from_states = ','.join(trans['from']) if len(trans['from']) > 1 else trans['from'][0]
            to_state = trans['to']
            label = trans.get('label', action)
            
            diagram += f"    {from_states} -->|{label}| {to_state}\n"
        
        diagram += "```"
        return diagram
    
    def get_state_mapping_for_ai(self):
        """生成 Ticket 状态与 AI 审核点的映射"""
        
        mapping = {
            'new': {
                'ai_stage': 'requirements',
                'checkpoint': '#1',
                'description': '需求收集阶段',
                'ai_action': '解析需求并请求用户确认'
            },
            'analysis': {
                'ai_stage': 'architecture',
                'checkpoint': '#2',
                'description': '架构设计阶段',
                'ai_action': '设计架构并提供方案选择'
            },
            'design': {
                'ai_stage': 'architecture',
                'checkpoint': '#2',
                'description': '详细设计阶段',
                'ai_action': '完善架构细节'
            },
            'development': {
                'ai_stage': 'code_generation',
                'checkpoint': '#3, #4, #5',
                'description': '代码生成与优化',
                'ai_action': '生成代码并通过审核点 3-5'
            },
            'review': {
                'ai_stage': 'final_review',
                'checkpoint': '#6',
                'description': '代码审查阶段',
                'ai_action': '执行最终审查并请求确认'
            },
            'testing': {
                'ai_stage': 'test_validation',
                'checkpoint': '#7',
                'description': '测试验证阶段',
                'ai_action': '运行自动化测试并反馈结果'
            },
            'documentation': {
                'ai_stage': 'documentation',
                'checkpoint': 'N/A',
                'description': '文档编写阶段',
                'ai_action': '生成 README 和 API 文档'
            },
            'ready': {
                'ai_stage': 'deployment_ready',
                'checkpoint': 'N/A',
                'description': '准备发布',
                'ai_action': '准备部署清单和验收测试'
            },
            'released': {
                'ai_stage': 'completed',
                'checkpoint': 'N/A',
                'description': '已发布',
                'ai_action': '任务完成'
            }
        }
        
        return mapping
    
    def suggest_ticket_transition(self, current_state: str, ai_checkpoint: str):
        """根据 AI 审核点建议 Ticket 状态转换"""
        
        state_mapping = self.get_state_mapping_for_ai()
        
        suggestions = []
        
        for state, mapping in state_mapping.items():
            if mapping['checkpoint'] == ai_checkpoint:
                # 找到可以转换到此状态的 action
                for action, trans in self.transitions.items():
                    if trans['to'] == state and current_state in trans['from']:
                        suggestions.append({
                            'action': action,
                            'to_state': state,
                            'label': trans.get('label', action),
                            'ai_message': f"建议 Ticket 状态更新为 '{state}'（{mapping['description']}）"
                        })
        
        return suggestions
    
    def generate_ai_checkpoint_message(self, checkpoint: str, ticket_info: Optional[Dict] = None):
        """生成包含 Ticket 信息的审核点消息"""
        
        state_mapping = self.get_state_mapping_for_ai()
        
        # 找到对应的 Ticket 状态
        ticket_state = None
        ticket_id = None
        
        if ticket_info:
            ticket_state = ticket_info.get('state', 'new')
            ticket_id = ticket_info.get('id', 'N/A')
        
        message = ""
        
        if ticket_id and ticket_state:
            message = f"🤖 [人工审核请求 {checkpoint} - Ticket #{ticket_id} 状态：{ticket_state}]\n\n"
        else:
            message = f"🤖 [人工审核请求 {checkpoint}]\n\n"
        
        # 添加 Ticket 相关信息
        if ticket_info:
            custom_fields_info = []
            for field, info in self.custom_fields.items():
                if field in ticket_info:
                    value = ticket_info[field]
                    custom_fields_info.append(f"- {info['label']}: {value}")
            
            if custom_fields_info:
                message += "【Ticket 自定义字段】\n"
                message += '\n'.join(custom_fields_info) + "\n\n"
        
        return message
    
    def create_ticket_sync_report(self, ticket_data: List[Dict]):
        """创建 Ticket 同步状态报告"""
        
        report = {
            'timestamp': datetime.now().isoformat(),
            'total_tickets': len(ticket_data),
            'state_distribution': {},
            'ai_sync_status': {},
            'recommendations': []
        }
        
        # 统计各状态的 Ticket 数
        for ticket in ticket_data:
            state = ticket.get('state', 'new')
            if state not in report['state_distribution']:
                report['state_distribution'][state] = 0
            report['state_distribution'][state] += 1
        
        # 分析 AI 同步状态
        state_mapping = self.get_state_mapping_for_ai()
        
        for state, mapping in state_mapping.items():
            count = report['state_distribution'].get(state, 0)
            if count > 0:
                report['ai_sync_status'][state] = {
                    'count': count,
                    'ai_stage': mapping['ai_stage'],
                    'checkpoint': mapping['checkpoint'],
                    'sync_needed': False
                }
        
        # 生成同步建议
        for ticket in ticket_data:
            state = ticket.get('state', 'new')
            
            # 检查是否有停滞的 Ticket
            if state in ['analysis', 'design', 'development']:
                if 'update_time' in ticket:
                    # 假设超过 2 天未更新视为停滞
                    update_time = datetime.fromisoformat(ticket['update_time'])
                    if (datetime.now() - update_time).days > 2:
                        report['recommendations'].append({
                            'ticket_id': ticket.get('id'),
                            'issue': f"Ticket 在 '{state}' 状态停滞超过 2 天",
                            'suggestion': "建议检查是否有阻塞问题或需要人工介入"
                        })
        
        return report
    
    def export_workflow_json(self, output_file: str):
        """导出工作流配置为 JSON"""
        
        export_data = {
            'states': self.ticket_states,
            'transitions': self.transitions,
            'custom_fields': self.custom_fields,
            'ai_mapping': self.get_state_mapping_for_ai(),
            'workflow_diagram': self.get_workflow_diagram()
        }
        
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(export_data, f, indent=2, ensure_ascii=False)
        
        return export_data

def simulate_ticket_state_sync(ticket_id: str, current_state: str, ai_checkpoint: str):
    """模拟 Ticket 状态同步"""
    
    integration = TracWorkflowIntegration('/opt/odoo-dev/odoo19-trac-workflow.ini')
    
    suggestions = integration.suggest_ticket_transition(current_state, ai_checkpoint)
    
    print(f"🎫 Ticket #{ticket_id} 当前状态：{current_state}")
    print(f"AI 审核点：{ai_checkpoint}")
    print()
    
    if suggestions:
        print("【状态转换建议】")
        for idx, suggestion in enumerate(suggestions, 1):
            print(f"{idx}. 执行 '{suggestion['action']}' → 状态 '{suggestion['to_state']}'")
            print(f"   {suggestion['ai_message']}")
        
        print()
        print("【自动同步选项】")
        print("A) 自动更新 Ticket 状态（推荐）")
        print("B) 生成 Trac 命令供手动执行")
        print("C) 跳过状态同步")
    else:
        print("⚠️  当前状态无需转换")
    
    return suggestions

def main():
    """主函数"""
    
    print("🔗 Trac Workflow 深度集成系统")
    print("=" * 60)
    print()
    
    if len(sys.argv) < 2:
        # 默认：分析工作流配置
        integration = TracWorkflowIntegration('/opt/odoo-dev/odoo19-trac-workflow.ini')
        
        print("【Ticket 状态列表】")
        for state in integration.ticket_states:
            if state and state != '<none>':
                print(f"  - {state}")
        print()
        
        print("【状态转换映射】")
        for action, trans in integration.transitions.items():
            label = trans.get('label', action)
            from_states = ','.join(trans['from'])
            to_state = trans['to']
            print(f"  {label}: {from_states} → {to_state}")
        print()
        
        print("【自定义字段】")
        for field, info in integration.custom_fields.items():
            print(f"  - {field} ({info['type']})")
        print()
        
        # 导出工作流
        output_file = '/tmp/trac_workflow_export.json'
        integration.export_workflow_json(output_file)
        print(f"工作流已导出：{output_file}")
        
        # 显示 AI 映射
        print()
        print("【AI 审核点映射】")
        state_mapping = integration.get_state_mapping_for_ai()
        for state, mapping in state_mapping.items():
            if state in integration.ticket_states:
                print(f"  {state} → AI {mapping['checkpoint']}: {mapping['description']}")
        
    elif sys.argv[1] == 'sync':
        # 模拟状态同步
        if len(sys.argv) < 4:
            print("用法: trac-integration.py sync <ticket_id> <current_state> <checkpoint>")
            print("示例: trac-integration.py sync 123 development #5")
            sys.exit(1)
        
        ticket_id = sys.argv[2]
        current_state = sys.argv[3]
        ai_checkpoint = sys.argv[4]
        
        simulate_ticket_state_sync(ticket_id, current_state, ai_checkpoint)
    
    elif sys.argv[1] == 'report':
        # 生成 Ticket 状态报告
        print("📊 Ticket 状态同步报告")
        print("（需要从 Trac 获取实时数据，此为演示）")
        
        # 模拟数据
        sample_tickets = [
            {'id': '123', 'state': 'new', 'update_time': '2026-06-25T10:00:00'},
            {'id': '124', 'state': 'development', 'update_time': '2026-06-20T10:00:00'},
            {'id': '125', 'state': 'review', 'update_time': '2026-06-26T14:00:00'},
        ]
        
        integration = TracWorkflowIntegration('/opt/odoo-dev/odoo19-trac-workflow.ini')
        report = integration.create_ticket_sync_report(sample_tickets)
        
        print(json.dumps(report, indent=2, ensure_ascii=False))
    
    else:
        print(f"未知命令: {sys.argv[1]}")
        print("可用命令:")
        print("  trac-integration.py         - 分析工作流")
        print("  trac-integration.py sync    - 模拟状态同步")
        print("  trac-integration.py report  - 生成状态报告")

if __name__ == '__main__':
    main()