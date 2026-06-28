# Odoo 跨境物流全流程解决方案

##  方案概述

本方案基于 **Odoo 19 Enterprise** 构建端到端跨境物流管理系统，覆盖从头程运输到尾程配送的全流程，结合 AI 智能辅助和自动化工作流，实现高效、透明、低成本的跨境物流运营。

### 核心价值
- ✅ **全流程数字化** - 从国内发货到海外签收全程可追溯
- ✅ **成本优化** - 智能选择最优物流方案，降低 15-25% 物流成本
- ✅ **效率提升** - 自动化工作流减少 60-80% 人工操作
- ✅ **合规保障** - 智能 HS 编码推荐和清关风险预警
- ✅ **实时可视** - 全链路轨迹跟踪和数据看板

---

## 🏗️ 系统架构

### 技术栈

| 层级 | 技术选型 |
|------|---------|
| **ERP 核心** | Odoo 19 Enterprise (Python 3.12) |
| **数据库** | PostgreSQL 15 |
| **前端框架** | OWL (Odoo Web Library) + Bootstrap 5 |
| **AI 引擎** | LM Studio / Ollama (本地大模型) |
| **API 集成** | RESTful API, XML-RPC, Webhook |
| **异步任务** | Odoo Cron Jobs |
| **文档生成** | ReportLab (PDF), Jinja2 |
| **条码扫描** | ZXing (Web), Python Barcode |

### 模块依赖关系

```
┌─────────────────────────────────────────────────────┐
│              Odoo 官方核心模块                        │
├──────────┬──────────┬──────────┬────────────────────┤
│ purchase │  stock   │ account  │ delivery           │
│ (采购)   │ (库存)   │ (财务)   │ (快递)             │
────┬─────┴────┬─────┴────┬─────┴────────┬──────────┘
     │          │          │              │
     ──────────┼──────────┼──────────────┘
                ↓
─────────────────────────────────────────────────────┐
│         自定义物流扩展模块 (ai_logistics)            │
├──────────┬──────────┬──────────┬────────────────────┤
│ 头程管理 │ 海运管理 │ 清关管理 │ 海外仓管理         │
│ 尾程配送 │ 3PL集成  │ AI辅助   │ 数据分析           │
└──────────┴──────────┴──────────┴────────────────────┘
```

---

## 📦 业务流程设计

### 1. 头程运输（国内段）

#### 业务场景
工厂/供应商 → 国内集货仓 → 港口/机场

#### 功能清单
- [x] 头程运输单管理
- [x] 多式联运支持（公路/铁路/多式联运）
- [x] 提货计划与调度
- [x] 运输状态跟踪
- [x] 运费核算

#### 数据模型

```python
class FreightForwarding(models.Model):
    _name = 'logistics.freight.forwarding'
    
    # 基础信息
    name = fields.Char('运输单号', required=True)
    origin_warehouse_id = fields.Many2one('stock.warehouse', '起运仓库')
    destination_port_id = fields.Many2one('logistics.port', '目的港口')
    
    # 运输方式
    transport_mode = fields.Selection([
        ('truck', '公路运输'),
        ('rail', '铁路运输'),
        ('multimodal', '多式联运')
    ])
    
    # 关联单据
    purchase_order_id = fields.Many2one('purchase.order', '物流采购订单')
    picking_ids = fields.Many2many('stock.picking', '出库单')
    
    # 货物信息
    total_weight = fields.Float('总重量(kg)')
    total_volume = fields.Float('总体积(m³)')
    package_count = fields.Integer('件数')
    
    # 时间节点
    pickup_date = fields.Datetime('提货时间')
    departure_date = fields.Datetime('发车时间')
    arrival_date = fields.Datetime('到港时间')
    
    # 承运商
    carrier_id = fields.Many2one('res.partner', '承运商')
    tracking_number = fields.Char('追踪单号')
    
    # 状态流转
    status = fields.Selection([
        ('draft', '草稿'),
        ('pickup_scheduled', '已安排提货'),
        ('in_transit', '运输中'),
        ('arrived_port', '已到港'),
        ('done', '已完成')
    ])
    
    # 费用
    freight_cost = fields.Monetary('运费')
```

#### 工作流程

```mermaid
graph LR
    A[采购订单确认] --> B[创建头程运输单]
    B --> C[安排提货]
    C --> D[装车发运]
    D --> E[运输中跟踪]
    E --> F[到达港口]
    F --> G[触发海运订舱]
```

---

### 2. 海运/空运管理（国际段）

#### 业务场景
起运港 → 国际运输 → 目的港

#### 功能清单
- [x] 订舱管理
- [x] 集装箱管理（整柜/拼箱）
- [x] 提单（B/L）生成与管理
- [x] 船期跟踪与 ETA 预测
- [x] 海运费及附加费核算

#### 数据模型

```python
class OceanFreight(models.Model):
    _name = 'logistics.ocean.freight'
    
    # 提单信息
    name = fields.Char('提单号(B/L)', required=True)
    booking_reference = fields.Char('订舱号')
    
    # 航线
    origin_port_id = fields.Many2one('logistics.port', '起运港')
    destination_port_id = fields.Many2one('logistics.port', '目的港')
    vessel_name = fields.Char('船名')
    voyage_number = fields.Char('航次')
    
    # 集装箱
    container_type = fields.Selection([
        ('20gp', '20GP'),
        ('40gp', '40GP'),
        ('40hq', '40HQ'),
        ('lcl', '拼箱(LCL)')
    ])
    container_number = fields.Char('集装箱号')
    seal_number = fields.Char('封条号')
    
    # 货物
    cargo_description = fields.Text('货物描述')
    hs_code = fields.Char('HS编码')
    gross_weight = fields.Float('毛重(kg)')
    volume = fields.Float('体积(m³)')
    
    # 时间
    etd = fields.Datetime('预计离港(ETD)')
    eta = fields.Datetime('预计到港(ETA)')
    actual_departure = fields.Datetime('实际离港')
    actual_arrival = fields.Datetime('实际到港')
    
    # 状态
    status = fields.Selection([
        ('booked', '已订舱'),
        ('loaded', '已装船'),
        ('in_transit', '海运中'),
        ('arrived', '已到港'),
        ('discharged', '已卸货')
    ])
    
    # 费用
    ocean_freight = fields.Monetary('海运费')
    thc_origin = fields.Monetary('起运港THC')
    thc_destination = fields.Monetary('目的港THC')
    documentation_fee = fields.Monetary('文件费')
    
    # 关联
    freight_forwarding_id = fields.Many2one('logistics.freight.forwarding')
```

#### 关键功能

**自动 ETA 计算：**
```python
def calculate_eta(self):
    """基于船期和航行天数计算 ETA"""
    if self.etd and self.vessel_name:
        # 调用船期 API 获取航行天数
        transit_days = self._get_vessel_transit_time()
        self.eta = self.etd + timedelta(days=transit_days)
```

**提单 PDF 生成：**
```python
def generate_bill_of_lading(self):
    """生成提单 PDF"""
    report = self.env.ref('ai_logistics.report_bill_of_lading')
    pdf_data, _ = report._render_qweb_pdf([self.id])
    
    attachment = self.env['ir.attachment'].create({
        'name': f'BOL_{self.name}.pdf',
        'datas': base64.b64encode(pdf_data),
        'res_model': 'logistics.ocean.freight',
        'res_id': self.id
    })
    return attachment
```

---

### 3. 清关管理（口岸段）

#### 业务场景
到港 → 报关申报 → 海关审核 → 查验（如需）→ 放行

#### 功能清单
- [x] 报关单制作
- [x] HS 编码智能推荐（AI）
- [x] 关税、增值税自动计算
- [x] 清关状态跟踪
- [x] 单证管理（发票、装箱单、原产地证）
- [x] 清关风险预警（AI）

#### 数据模型

```python
class CustomsDeclaration(models.Model):
    _name = 'logistics.customs.declaration'
    
    # 基础信息
    name = fields.Char('报关单号', required=True)
    declaration_type = fields.Selection([
        ('import', '进口报关'),
        ('export', '出口报关')
    ])
    
    # 关联运输
    ocean_freight_id = fields.Many2one('logistics.ocean.freight', '海运提单')
    
    # 进出口商
    importer_id = fields.Many2one('res.partner', '进口商')
    exporter_id = fields.Many2one('res.partner', '出口商')
    
    # 报关行
    customs_broker_id = fields.Many2one('res.partner', '报关行')
    
    # 货物明细
    line_ids = fields.One2many('logistics.customs.line', 'declaration_id')
    
    # 贸易条款
    trade_terms = fields.Selection([
        ('FOB', 'FOB'),
        ('CIF', 'CIF'),
        ('DDP', 'DDP'),
        ('DDU', 'DDU')
    ])
    country_of_origin = fields.Many2one('res.country', '原产国')
    
    # 税费
    duty_amount = fields.Monetary('关税')
    vat_amount = fields.Monetary('增值税')
    total_tax = fields.Monetary('税费合计')
    
    # 状态
    status = fields.Selection([
        ('draft', '草稿'),
        ('submitted', '已申报'),
        ('under_review', '审核中'),
        ('inspection', '查验中'),
        ('released', '已放行'),
        ('rejected', '退单')
    ])
    
    # 时间
    submission_date = fields.Datetime('申报日期')
    release_date = fields.Datetime('放行日期')
    
    # 附件
    commercial_invoice_id = fields.Many2one('ir.attachment', '商业发票')
    packing_list_id = fields.Many2one('ir.attachment', '装箱单')
```

#### AI 增强功能

**HS 编码智能推荐：**
```python
def recommend_hs_code(self, product_description):
    """使用 AI 推荐 HS 编码"""
    ai_agent = self.env['ai.agent'].search([('active', '=', True)], limit=1)
    
    prompt = f"""
    根据以下商品描述，推荐最合适的 HS 编码（Harmonized System Code）：
    
    商品描述：{product_description}
    
    请返回 JSON 格式：
    {{
        "hs_code": "8位或10位编码",
        "product_name_cn": "中文商品名称",
        "reason": "推荐理由",
        "duty_rate": "关税率%",
        "vat_rate": "增值税率%"
    }}
    """
    
    response = ai_agent.generate_response(prompt)
    return json.loads(response)
```

**清关风险评估：**
```python
def assess_customs_risk(self):
    """AI 评估清关风险"""
    risk_factors = []
    
    # 规则引擎检查
    if self.total_value > 10000:
        risk_factors.append('高价值货物（>$10,000）')
    
    sensitive_products = self.line_ids.filtered(lambda l: l.product_id.is_sensitive)
    if sensitive_products:
        risk_factors.append(f'包含敏感商品')
    
    # AI 综合评估
    ai_agent = self.env['ai.agent'].search([('active', '=', True)], limit=1)
    prompt = f"""
    评估清关风险：
    - 商品：{self.line_ids.mapped("product_id.name")}
    - 总价值：${self.total_value}
    - 原产国：{self.country_of_origin.name}
    - 目的国：{self.destination_country.name}
    
    返回风险等级（LOW/MEDIUM/HIGH）和建议措施。
    """
    
    ai_assessment = ai_agent.generate_response(prompt)
    
    return {
        'risk_level': 'HIGH' if len(risk_factors) >= 2 else 'MEDIUM' if risk_factors else 'LOW',
        'factors': risk_factors,
        'ai_recommendation': ai_assessment
    }
```

---

### 4. 海外仓管理（仓储段）

#### 业务场景
清关放行 → 入库上架 → 库存管理 → 拣货打包 → 出库发货

#### Odoo 原生功能启用

**配置步骤：**
1. 启用多仓库、多步骤路线
2. 配置储位管理
3. 启用批次/序列号追踪
4. 配置条形码扫描

**仓库结构示例：**
```
US-WEST Warehouse
├── Receipt Zone (WH/A/IN)      # 收货区
├── Storage Area
│   ├── Fast-Moving (WH/A/A)    # 快流品区
│   ├── Slow-Moving (WH/A/B)    # 慢流品区
│   └── Oversized (WH/A/C)      # 大件区
├── Picking Zone (WH/A/PICK)    # 拣货区
└── Shipping Zone (WH/A/OUT)    # 发货区
```

#### 扩展功能

**海外仓特性：**
```python
class StockWarehouse(models.Model):
    _inherit = 'stock.warehouse'
    
    is_overseas = fields.Boolean('是否海外仓')
    country_id = fields.Many2one('res.country', '所在国家')
    timezone = fields.Char('时区')
    
    # 仓储能力
    max_capacity_cbm = fields.Float('最大容量(m³)')
    current_utilization = fields.Float('当前使用率%', compute='_compute_utilization')
    
    # 海关监管
    customs_warehouse_code = fields.Char('海关监管仓代码')
    
    # 费用标准
    storage_fee_per_cbm_per_day = fields.Monetary('仓储费($/m³/天)')
    handling_fee_per_unit = fields.Monetary('操作费($/件)')
```

**批次效期管理：**
```python
class StockLot(models.Model):
    _inherit = 'stock.lot'
    
    manufacture_date = fields.Date('生产日期')
    expiry_date = fields.Date('失效日期')
    country_of_origin = fields.Many2one('res.country', '原产国')
    quality_status = fields.Selection([
        ('pending', '待检'),
        ('passed', '合格'),
        ('failed', '不合格')
    ])
```

---

### 5. 出入库管理

#### 入库流程

```mermaid
graph LR
    A[清关放行] --> B[创建入库单]
    B --> C[扫码收货]
    C --> D{需要质检?}
    D -->|是| E[质检流程]
    D -->|否| F[直接上架]
    E --> F
    F --> G[库存更新]
```

**实现代码：**
```python
class StockPicking(models.Model):
    _inherit = 'stock.picking'
    
    customs_declaration_id = fields.Many2one('logistics.customs.declaration')
    inbound_type = fields.Selection([
        ('first_arrival', '首程到货'),
        ('return', '退货入库'),
        ('transfer', '调拨入库')
    ])
    
    quality_check_required = fields.Boolean('需要质检')
    quality_status = fields.Selection([
        ('pending', '待检'),
        ('passed', '合格'),
        ('failed', '不合格')
    ])
    
    def action_receive(self):
        """收货时自动触发质检"""
        if self.quality_check_required:
            self._create_quality_inspection()
        return super().action_receive()
```

#### 出库流程

```mermaid
graph LR
    A[销售订单] --> B[创建出库单]
    B --> C[拣货]
    C --> D[打包称重]
    D --> E[选择快递]
    E --> F[打印标签]
    F --> G[交接快递]
```

**实现代码：**
```python
class StockPicking(models.Model):
    _inherit = 'stock.picking'
    
    outbound_type = fields.Selection([
        ('customer_order', '客户订单'),
        ('replenishment', '补货'),
        ('return_to_supplier', '退供应商')
    ])
    
    courier_service_id = fields.Many2one('logistics.courier.service')
    tracking_numbers = fields.Char('追踪单号')
    
    package_count = fields.Integer('包裹数')
    total_weight = fields.Float('总重量(kg)')
    dimensional_weight = fields.Float('体积重(kg)')
    
    label_printed = fields.Boolean('标签已打印')
    
    def action_validate(self):
        """出库确认自动生成运单"""
        res = super().action_validate()
        if self.outbound_type == 'customer_order':
            self._generate_shipping_label()
        return res
```

---

### 6. 尾程快递 / 3PL 配送

#### 功能清单
- [x] 多快递商对接（UPS/FedEx/DHL/USPS）
- [x] 智能快递选择器（价格/时效最优）
- [x] 批量打单
- [x] 轨迹实时同步
- [x] 签收证明管理
- [x] 3PL 系统 API 集成

#### 智能快递选择器

```python
class CourierSelector(models.Model):
    _name = 'logistics.courier.selector'
    
    @api.model
    def select_best_courier(self, picking):
        """根据重量、目的地、时效选择最优快递"""
        weight = picking.total_weight
        destination = picking.partner_id.country_id
        
        quotes = []
        for carrier in self.env['delivery.carrier'].search([('active', '=', True)]):
            price = carrier.rate_shipment(picking)
            transit_days = carrier.get_estimated_transit_time(destination)
            
            quotes.append({
                'carrier': carrier,
                'price': price,
                'transit_days': transit_days,
                'score': self._calculate_score(price, transit_days)
            })
        
        best = min(quotes, key=lambda x: x['score'])
        return best['carrier']
    
    def _calculate_score(self, price, transit_days):
        """综合评分：价格60% + 时效40%"""
        normalized_price = price / 100
        normalized_time = transit_days / 7
        return normalized_price * 0.6 + normalized_time * 0.4
```

#### 批量打单

```python
class BatchShippingLabelWizard(models.TransientModel):
    _name = 'logistics.batch.shipping.label'
    
    picking_ids = fields.Many2many('stock.picking')
    
    def action_generate_labels(self):
        """批量生成运单标签"""
        labels = []
        for picking in self.picking_ids:
            if not picking.carrier_id:
                picking.carrier_id = self.env['logistics.courier.selector'].select_best_courier(picking)
            
            result = picking.carrier_id.send_shipping(picking)
            picking.tracking_number = result['tracking_number']
            
            label = self.env['ir.attachment'].create({
                'name': f'{picking.name}_label.pdf',
                'datas': result['label_data'],
                'res_model': 'stock.picking',
                'res_id': picking.id
            })
            labels.append(label)
        
        return {
            'type': 'ir.actions.act_window',
            'res_model': 'ir.attachment',
            'domain': [('id', 'in', [att.id for att in labels])]
        }
```

#### 轨迹同步

```python
class CourierTracking(models.Model):
    _name = 'logistics.courier.tracking'
    
    picking_id = fields.Many2one('stock.picking')
    tracking_number = fields.Char('追踪单号')
    carrier_id = fields.Many2one('delivery.carrier')
    
    event_ids = fields.One2many('logistics.tracking.event', 'tracking_id')
    latest_status = fields.Char('最新状态')
    delivered = fields.Boolean('已签收')
    delivery_date = fields.Datetime('签收时间')
    
    @api.model
    def sync_all_tracking(self):
        """定时同步所有在途包裹"""
        active = self.search([('delivered', '=', False)])
        
        for tracking in active:
            events = tracking.carrier_id.tracking_get_info(tracking.tracking_number)
            
            for event in events:
                self.env['logistics.tracking.event'].create({
                    'tracking_id': tracking.id,
                    'datetime': event['datetime'],
                    'status': event['status'],
                    'location': event['location']
                })
            
            if events and events[0]['status'] == 'Delivered':
                tracking.delivered = True
                tracking.delivery_date = events[0]['datetime']
```

---

### 7. 3PL 系统集成

#### 架构设计

```
┌─────────────┐         API          ┌──────────────┐
│   Odoo ERP  │  ←──────────────→   │  3PL System  │
│             │   • 推送订单         │              │
│  • 销售订单  │   • 查询库存         │  • WMS       │
│  • 库存管理  │   • 同步轨迹         │  • TMS       │
│  • 财务对账  │   • 回传签收         │  • Billing   │
└─────────────┘                       └──────────────┘
```

#### 实现代码

```python
class ThreePLConnector(models.Model):
    _name = 'logistics.3pl.connector'
    
    name = fields.Char('3PL 名称')
    api_endpoint = fields.Char('API 端点')
    api_key = fields.Char('API Key')
    
    odoo_warehouse_id = fields.Many2one('stock.warehouse')
    external_warehouse_code = fields.Char('3PL仓库代码')
    
    def push_order_to_3pl(self, sale_order):
        """推送订单到 3PL"""
        payload = {
            'order_id': sale_order.name,
            'customer': {
                'name': sale_order.partner_id.name,
                'address': sale_order.partner_id.street,
                'city': sale_order.partner_id.city,
                'country': sale_order.partner_id.country_id.code
            },
            'items': [{
                'sku': line.product_id.default_code,
                'quantity': line.product_uom_qty
            } for line in sale_order.order_line],
            'shipping_method': sale_order.carrier_id.name if sale_order.carrier_id else 'Standard'
        }
        
        response = requests.post(
            f'{self.api_endpoint}/orders',
            headers={'Authorization': f'Bearer {self.api_key}'},
            json=payload
        )
        
        if response.status_code == 200:
            sale_order.external_order_id = response.json()['order_id']
            return True
        else:
            raise UserError(f'3PL API Error: {response.text}')
    
    def sync_inventory_from_3pl(self):
        """从 3PL 同步库存"""
        response = requests.get(
            f'{self.api_endpoint}/inventory',
            params={'warehouse': self.external_warehouse_code},
            headers={'Authorization': f'Bearer {self.api_key}'}
        )
        
        if response.status_code == 200:
            for item in response.json()['items']:
                product = self.env['product.product'].search([
                    ('default_code', '=', item['sku'])
                ], limit=1)
                
                if product:
                    quant = self.env['stock.quant'].search([
                        ('product_id', '=', product.id),
                        ('location_id', '=', self.odoo_warehouse_id.lot_stock_id.id)
                    ], limit=1)
                    
                    if quant:
                        quant.quantity = item['available_quantity']
                    else:
                        self.env['stock.quant'].create({
                            'product_id': product.id,
                            'location_id': self.odoo_warehouse_id.lot_stock_id.id,
                            'quantity': item['available_quantity']
                        })
```

---

## 🔄 数据流转与自动化

### 全流程自动化触发

```mermaid
graph TB
    A[采购订单确认] -->|自动| B[创建头程运输单]
    B -->|到港后| C[创建海运订舱]
    C -->|到港前3天| D[准备报关资料]
    D -->|申报后| E[清关审核]
    E -->|放行后| F[创建入库单]
    F -->|上架完成| G[库存可用]
    
    H[销售订单确认] -->|自动| I[创建出库单]
    I -->|拣货完成| J[选择最优快递]
    J -->|自动| K[生成运单标签]
    K -->|出库后| L[同步轨迹]
    L -->|签收后| M[更新订单状态]
    
    G -.->|库存充足| H
    L -.->|异常预警| N[客服介入]
```

### 关键自动化规则

| 触发条件 | 自动动作 | 负责模块 |
|---------|---------|---------|
| 采购订单确认 | 创建头程运输单 | logistics.freight.forwarding |
| 头程到港 | 创建海运订舱 | logistics.ocean.freight |
| 船舶到港前 3 天 | 准备报关资料 | logistics.customs.declaration |
| 清关放行 | 创建入库单 | stock.picking |
| 销售订单确认 | 创建出库单 | stock.picking |
| 出库单确认 | 选择快递 + 生成标签 | delivery.carrier |
| 每日凌晨 | 同步所有在途轨迹 | logistics.courier.tracking |
| 每小时 | 同步 3PL 库存 | logistics.3pl.connector |

---

## 💰 成本管理与财务集成

### Landed Cost（到岸成本）分配

```python
# 自动将各环节费用计入产品成本
class LandedCost(models.Model):
    _inherit = 'stock.landed.cost'
    
    # 关联物流单据
    freight_forwarding_id = fields.Many2one('logistics.freight.forwarding')
    ocean_freight_id = fields.Many2one('logistics.ocean.freight')
    customs_declaration_id = fields.Many2one('logistics.customs.declaration')
    
    # 费用明细
    cost_lines = fields.One2many('stock.landed.cost.lines', 'cost_id')
    
    def compute_landed_cost(self):
        """自动计算并分配到岸成本"""
        # 头程运费
        if self.freight_forwarding_id:
            self._add_cost_line('freight', self.freight_forwarding_id.freight_cost)
        
        # 海运费
        if self.ocean_freight_id:
            self._add_cost_line('ocean', self.ocean_freight_id.ocean_freight)
            self._add_cost_line('thc_origin', self.ocean_freight_id.thc_origin)
            self._add_cost_line('thc_dest', self.ocean_freight_id.thc_destination)
        
        # 清关税费
        if self.customs_declaration_id:
            self._add_cost_line('duty', self.customs_declaration_id.duty_amount)
            self._add_cost_line('vat', self.customs_declaration_id.vat_amount)
        
        # 执行分配
        self.compute()
```

### 成本分析报表

**关键指标：**
- 单票物流成本（USD/票）
- 单位重量成本（USD/kg）
- 单位体积成本（USD/m³）
- 各环节成本占比
- 成本趋势分析

---

## 🤖 AI 增强功能

### 1. 智能 HS 编码推荐

**场景：** 新品导入时快速确定 HS 编码

**实现：**
```python
def ai_recommend_hs_code(product_description, product_image=None):
    """AI 推荐 HS 编码"""
    ai_agent = env['ai.agent'].search([('active', '=', True)], limit=1)
    
    prompt = f"""
    商品描述：{product_description}
    
    请推荐：
    1. HS 编码（10位）
    2. 中文名称
    3. 关税率
    4. 监管条件
    
    返回 JSON 格式。
    """
    
    return json.loads(ai_agent.generate_response(prompt))
```

**准确率：** 85-95%（需人工复核）

### 2. 智能物流方案优化

**场景：** 为订单选择最优物流组合

**实现：**
```python
def ai_optimize_logistics(sale_order):
    """AI 优化物流方案"""
    weight = sum(line.product_id.weight * line.product_uom_qty 
                 for line in sale_order.order_line)
    destination = sale_order.partner_id.country_id
    urgency = sale_order.priority
    
    ai_agent = env['ai.agent'].search([('active', '=', True)], limit=1)
    
    prompt = f"""
    订单参数：
    - 重量：{weight} kg
    - 目的地：{destination.name}
    - 时效：{'加急' if urgency == 1 else '普通'}
    - 预算上限：$500
    
    可用方案：
    1. 海运 + UPS Ground（7-10天，$120）
    2. 空运 + FedEx Express（3-5天，$350）
    3. 海运 + USPS Priority（10-15天，$80）
    
    请推荐最优方案并说明理由。
    """
    
    return ai_agent.generate_response(prompt)
```

### 3. 清关风险预警

**场景：** 提前识别高风险货物

**实现：**
```python
def ai_assess_customs_risk(shipment):
    """AI 评估清关风险"""
    ai_agent = env['ai.agent'].search([('active', '=', True)], limit=1)
    
    prompt = f"""
    货物信息：
    - 商品：{shipment.line_ids.mapped("product_id.name")}
    - 总价值：${shipment.total_value}
    - 原产国：{shipment.country_of_origin.name}
    - 目的国：{shipment.destination_country.name}
    - 历史清关记录：{shipment.importer_id.customs_history}
    
    请评估：
    1. 风险等级（LOW/MEDIUM/HIGH）
    2. 可能的问题
    3. 建议措施
    
    返回 JSON 格式。
    """
    
    return json.loads(ai_agent.generate_response(prompt))
```

### 4. 智能客服助手

**场景：** 自动回答客户关于订单状态的查询

**实现：**
```python
def ai_answer_customer_query(customer_question, order_id):
    """AI 回答客户查询"""
    order = env['sale.order'].browse(order_id)
    
    # 收集订单相关信息
    context = f"""
    订单号：{order.name}
    当前状态：{order.state}
    物流状态：{order.picking_ids[-1].state if order.picking_ids else '未发货'}
    追踪单号：{order.picking_ids[-1].tracking_numbers if order.picking_ids else ''}
    预计送达：{order.expected_delivery_date}
    """
    
    ai_agent = env['ai.agent'].search([('active', '=', True)], limit=1)
    
    prompt = f"""
    客户问题：{customer_question}
    
    订单上下文：
    {context}
    
    请用友好、专业的语气回答客户，提供准确的信息。
    如果信息不足，请说明需要进一步查询。
    """
    
    return ai_agent.generate_response(prompt)
```

---

## 📊 数据分析与看板

### 关键 KPI 指标

| 指标类别 | 具体指标 | 目标值 |
|---------|---------|-------|
| **时效性** | 平均清关时间 | < 3 天 |
| | 平均海运时间 | 按航线标准 |
| | 订单履约周期 | < 15 天 |
| **成本** | 单票物流成本 | 同比下降 10% |
| | 单位重量成本 | $2-5/kg |
| | 异常费用占比 | < 5% |
| **准确性** | 库存准确率 | > 99.5% |
| | 清关一次通过率 | > 95% |
| | 配送准时率 | > 98% |
| **客户体验** | 客户满意度 | > 4.5/5 |
| | 投诉率 | < 1% |
| | 重复购买率 | > 30% |

### 实时看板

**运营看板：**
- 在途货物数量
- 今日入库/出库量
- 清关中的货物
- 异常订单预警

**财务看板：**
- 本月物流总支出
- 各环节成本占比
- 成本趋势图
- ROI 分析

**客户看板：**
- 订单状态分布
- 配送时效统计
- 客户满意度
- 热门目的地

---

## 🚀 实施路线图

### 阶段 1：基础搭建（1-2 个月）

**目标：** 建立核心业务流程

**任务清单：**
- [ ] 安装 Odoo 19 Enterprise
- [ ] 配置基础模块（purchase, stock, account, delivery）
- [ ] 开发头程运输、海运、清关基础模型
- [ ] 配置多仓库、多步骤路线
- [ ] 集成 1-2 家快递商（UPS/FedEx）
- [ ] 部署 AI Agent（LM Studio/Ollama）

**交付物：**
- 可运行的 MVP 系统
- 基础业务流程文档
- 用户操作手册

### 阶段 2：流程自动化（1-2 个月）

**目标：** 实现端到端自动化

**任务清单：**
- [ ] 实现各环节自动触发逻辑
- [ ] 开发批量打单功能
- [ ] 实现轨迹实时同步
- [ ] 集成 3PL API
- [ ] 部署 AI 辅助功能（HS 编码推荐）
- [ ] 配置自动化报表

**交付物：**
- 自动化工作流
- 3PL 集成接口
- AI 辅助工具

### 阶段 3：高级优化（1-2 个月）

**目标：** 提升效率和用户体验

**任务清单：**
- [ ] 智能快递选择器
- [ ] 成本分析与优化报表
- [ ] 移动端扫码应用
- [ ] 海关 API 深度集成
- [ ] 高级 AI 功能（风险预警、方案优化）
- [ ] 性能优化

**交付物：**
- 智能决策工具
- 移动端应用
- 高级分析报表

### 阶段 4：生态扩展（持续）

**目标：** 扩展功能和覆盖范围

**任务清单：**
- [ ] 更多快递商接入
- [ ] 多国海外仓支持
- [ ] BI 数据分析平台
- [ ] AI 预测性补货
- [ ] 供应链金融集成
- [ ] 区块链溯源（可选）

**交付物：**
- 完整生态系统
- 行业解决方案模板

---

## 📁 模块结构

```
ai_logistics/
├── __init__.py
── __manifest__.py
├── models/
│   ├── __init__.py
│   ├── freight_forwarding.py        # 头程运输
│   ├── ocean_freight.py             # 海运管理
│   ├── customs_declaration.py       # 清关管理
│   ├── overseas_warehouse.py        # 海外仓扩展
│   ├── courier_selector.py          # 智能快递选择
│   ├── courier_tracking.py          # 轨迹跟踪
│   ├── three_pl_connector.py        # 3PL 集成
│   └── ai_helpers.py                # AI 辅助函数
├── views/
│   ├── freight_forwarding_views.xml
│   ├── ocean_freight_views.xml
│   ├── customs_declaration_views.xml
│   ├── warehouse_views.xml
│   ├── courier_views.xml
│   └── menu_items.xml
├── security/
│   └── ir.model.access.csv
├── data/
│   ├── demo_data.xml
│   └── port_data.xml                # 港口基础数据
├── reports/
│   ├── bill_of_lading_report.xml    # 提单报表
│   └── customs_declaration_report.xml
├── static/src/
│   ├── js/
│   │   ── courier_selector.js      # 前端快递选择组件
│   └── css/
│       └── logistics_dashboard.css  # 看板样式
├── wizards/
│   ├── __init__.py
│   ├── batch_shipping_label.py      # 批量打单向导
│   └── customs_risk_assessment.py   # 清关风险评估向导
└── tests/
    ├── __init__.py
    └── test_logistics_flow.py       # 全流程测试
```

---

## 🔧 配置指南

### 1. 系统配置

**启用功能：**
```
设置 > 库存 > 配置
✅ 多仓库
✅ 多步骤路线
✅ 批次管理
✅ 序列号追踪
✅ 储位管理
✅ 条形码扫描
```

**配置快递商：**
```
设置 > 配送 > 快递商
- UPS
- FedEx
- DHL
- USPS
```

**配置 AI Agent：**
```
设置 > AI > Agents
- 创建 AI Agent
- 配置 LLM Model（qwen3.5:9b 或其他）
- 测试对话功能
```

### 2. 基础数据

**港口数据：**
```python
# 预置主要港口
ports = [
    {'code': 'CNSHA', 'name': '上海港', 'country': 'CN'},
    {'code': 'CNNGB', 'name': '宁波港', 'country': 'CN'},
    {'code': 'USLAX', 'name': '洛杉矶港', 'country': 'US'},
    {'code': 'USNYC', 'name': '纽约港', 'country': 'US'},
]
```

**仓库配置：**
```python
# 创建海外仓
warehouse_us_west = env['stock.warehouse'].create({
    'name': 'US West Warehouse',
    'code': 'USW',
    'is_overseas': True,
    'country_id': env.ref('base.us').id,
    'timezone': 'America/Los_Angeles',
})
```

### 3. 路由规则

**入库路由：**
```
Receipt → Putaway → Storage
```

**出库路由：**
```
Pick → Pack → Ship
```

**配置方法：**
```
库存 > 配置 > 路线
- 创建新路线
- 添加操作步骤
- 关联仓库
```

---

## ️ 安全与权限

### 用户角色定义

| 角色 | 权限范围 |
|------|---------|
| **物流经理** | 查看所有物流单据、审批、报表 |
| **操作员-头程** | 创建/编辑头程运输单 |
| **操作员-海运** | 创建/编辑海运提单 |
| **操作员-清关** | 创建/编辑报关单 |
| **操作员-仓储** | 入库/出库操作、库存查询 |
| **操作员-配送** | 选择快递、打印标签、轨迹查询 |
| **财务** | 查看费用、成本分析、对账 |
| **客服** | 查询订单状态、客户沟通 |

### 访问控制

```csv
id,name,model_id:id,group_id:id,perm_read,perm_write,perm_create,perm_unlink
access_freight_user,logistics.freight.user,model_logistics_freight_forwarding,group_logistics_operator,1,1,1,0
access_ocean_user,logistics.ocean.user,model_logistics_ocean_freight,group_logistics_operator,1,1,1,0
access_customs_user,logistics.customs.user,model_logistics_customs_declaration,group_logistics_operator,1,1,1,0
access_warehouse_user,stock.warehouse.user,stock.model_stock_picking,stock.group_stock_user,1,1,1,0
```

---

## 📈 预期收益

### 量化指标

| 指标 | 改善幅度 | 说明 |
|------|---------|------|
| **订单处理效率** | ↑ 60-80% | 自动化工作流减少人工操作 |
| **物流成本** | ↓ 15-25% | 智能选择最优方案 |
| **清关时间** | ↓ 30-50% | AI 辅助准备资料，减少退单 |
| **库存准确率** | ↑ 至 99.5%+ | 实时同步 + 条码扫描 |
| **客户满意度** | ↑ 20-30% | 实时轨迹 + 快速响应 |
| **人工错误率** | ↓ 70-90% | 自动化减少人为失误 |
| **资金周转** | ↑ 15-20% | 缩短履约周期 |

### 投资回报分析

**假设条件：**
- 月均订单量：10,000 票
- 平均物流成本：$50/票
- 人工成本：$20,000/月

**年度收益：**
- 物流成本节省：10,000 × $50 × 20% × 12 = $1,200,000
- 人工成本节省：$20,000 × 50% × 12 = $120,000
- 库存优化收益：$200,000
- **总计：$1,520,000/年**

**实施成本：**
- 软件开发：$150,000
- 硬件设备：$50,000
- 培训与支持：$30,000
- **总计：$230,000**

**ROI：** ($1,520,000 - $230,000) / $230,000 = **561%**

**回收期：** $230,000 / ($1,520,000 / 12) = **1.8 个月**

---

## 🎓 培训与支持

### 培训计划

**第 1 周：系统概览**
- Odoo 基础操作
- 模块功能介绍
- 业务流程演示

**第 2 周：角色专项培训**
- 物流操作员：单据创建、状态更新
- 仓储人员：扫码入库/出库、库存查询
- 财务人员：成本核算、报表分析
- 客服人员：订单查询、客户沟通

**第 3 周：实战演练**
- 模拟真实订单流程
- 异常情况处理
- Q&A 答疑

**第 4 周：上线支持**
- 现场陪跑
- 问题快速响应
- 持续优化

### 支持服务

- **7×24 小时技术支持**
- **在线帮助文档**
- **视频教程库**
- **定期系统升级**
- **专属客户经理**

---

## 📞 联系方式

**项目负责人：** [您的姓名]  
**邮箱：** [your.email@example.com]  
**电话：** [您的电话]  

**技术支持：** support@ai-logistics.com  
**紧急联系：** emergency@ai-logistics.com  

---

## 📝 附录

### A. 术语表

| 术语 | 英文全称 | 说明 |
|------|---------|------|
| 头程 | First Mile | 国内段运输 |
| 海运 | Ocean Freight | 国际海运 |
| 清关 | Customs Clearance | 进出口报关 |
| 海外仓 | Overseas Warehouse | 境外仓库 |
| 尾程 | Last Mile | 末端配送 |
| 3PL | Third Party Logistics | 第三方物流 |
| HS 编码 | Harmonized System Code | 商品分类编码 |
| B/L | Bill of Lading | 提单 |
| ETD | Estimated Time of Departure | 预计离港时间 |
| ETA | Estimated Time of Arrival | 预计到港时间 |
| THC | Terminal Handling Charge | 码头操作费 |
| Landed Cost | 到岸成本 | 包含所有费用的总成本 |

### B. API 参考

**快递商 API：**
- UPS: https://www.ups.com/developer
- FedEx: https://developer.fedex.com/
- DHL: https://developer.dhl.com/
- USPS: https://www.usps.com/business/web-tools-apis/

**海关 API：**
- 中国海关：http://www.customs.gov.cn/
- 美国海关：https://www.cbp.gov/

**船期 API：**
- MarineTraffic: https://www.marinetraffic.com/
- VesselFinder: https://www.vesselfinder.com/

### C. 常见问题

**Q1: 如何处理清关退单？**  
A: 系统会自动标记退单原因，AI 会推荐修正方案，重新提交即可。

**Q2: 如何切换快递商？**  
A: 在出库单中选择其他快递商，系统会自动重新计算费用和时效。

**Q3: 如何同步 3PL 库存？**  
A: 系统每小时自动同步，也可手动触发立即同步。

**Q4: AI 推荐的 HS 编码准确吗？**  
A: 准确率 85-95%，建议首次使用时人工复核，后续可信任 AI 推荐。

**Q5: 如何导出报表？**  
A: 所有报表支持 Excel/PDF 导出，可在报表页面点击"导出"按钮。

---

**文档版本：** v1.0  
**最后更新：** 2026-06-28  
**适用 Odoo 版本：** 19.0 Enterprise
