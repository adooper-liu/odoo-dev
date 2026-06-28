#!/bin/bash
# Odoo 19 自定义模块创建脚本
# 用法: ./create-module.sh <模块名> [模块目录]

MODULE_NAME=""
MODULE_DIR="/opt/odoo-dev/odoo19_custom_addons"

if [ -z "" ]; then
    echo "用法: /bin/bash <模块名> [模块目录]"
    echo "示例: /bin/bash my_custom_module"
    exit 1
fi

# 使用 Odoo 自带的 scaffold 命令
source /opt/odoo-dev/.venv/bin/activate
python /opt/odoo-dev/odoo/odoo-bin scaffold "" "" --manifest_product_name=""

echo "✅ 模块已创建: /"
echo "📝 请编辑: //__manifest__.py"
