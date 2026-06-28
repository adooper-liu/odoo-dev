#!/bin/bash
# Odoo 19 开发环境启动脚本

VENV_PATH="/opt/.venv/bin/activate"
ODOO_BIN="/opt/odoo/odoo-bin"
CONF_FILE="/opt/odoo19-dev.conf"

# 激活虚拟环境
source "$VENV_PATH"

# 启动 Odoo（开发模式）
echo "🚀 启动 Odoo 19 开发环境..."
echo "   配置文件: $CONF_FILE"
echo "   日志文件: /home/tid/odoo19-dev.log"
echo "   访问地址: <ADDRESS_REDACTED>
echo ""

python "$ODOO_BIN" -c "$CONF_FILE" --dev=all "$@"
