#!/usr/bin/env bash
# Odoo 19 进程管理脚本
# 用法：
#   ./odoo-ctl.sh start    - 启动 Odoo
#   ./odoo-ctl.sh stop     - 停止 Odoo
#   ./odoo-ctl.sh restart  - 重启 Odoo
#   ./odoo-ctl.sh status   - 查看状态
#   ./odoo-ctl.sh upgrade <module> - 升级模块并重启

set -e
shopt -s globstar

ODOO_BIN="/opt/odoo-dev/.venv/bin/python /opt/odoo-dev/odoo/odoo-bin"
PYTHON="/opt/odoo-dev/.venv/bin/python"
CONF="/opt/odoo-dev/odoo19-dev.conf"
LOG="/home/tid/odoo19-dev.log"
PIDFILE="/tmp/odoo19-dev.pid"
DB="odoo19"

get_pid() {
    if [ -f "$PIDFILE" ]; then
        local pid=$(cat "$PIDFILE" 2>/dev/null)
        if [ -n "$pid" ] && kill -0 "$pid" 2>/dev/null; then
            echo "$pid"
            return 0
        fi
    fi
    pgrep -f "odoo-bin.*$CONF" 2>/dev/null | head -1 || true
}

do_start() {
    local pid=$(get_pid)
    if [ -n "$pid" ]; then
        echo "Odoo 已经在运行 (PID: $pid)"
        return 1
    fi
    echo "启动 Odoo 19..."
    nohup $ODOO_BIN -c "$CONF" >> "$LOG" 2>&1 &
    echo $! > "$PIDFILE"
    sleep 2
    pid=$(get_pid)
    if [ -n "$pid" ]; then
        echo "✅ Odoo 启动成功 (PID: $pid)"
        echo "日志: tail -f $LOG"
    else
        echo "❌ Odoo 启动失败，请检查日志: $LOG"
        return 1
    fi
}

do_stop() {
    local pid=$(get_pid)
    if [ -z "$pid" ]; then
        echo "Odoo 未在运行"
        rm -f "$PIDFILE"
        return 0
    fi
    echo "停止 Odoo (PID: $pid)..."
    kill "$pid" 2>/dev/null || true
    for i in $(seq 1 10); do
        if ! kill -0 "$pid" 2>/dev/null; then
            break
        fi
        sleep 0.5
    done
    if kill -0 "$pid" 2>/dev/null; then
        echo "强制停止..."
        kill -9 "$pid" 2>/dev/null || true
        sleep 1
    fi
    rm -f "$PIDFILE"
    echo "✅ Odoo 已停止"
}

do_status() {
    local pid=$(get_pid)
    if [ -n "$pid" ]; then
        echo "✅ Odoo 运行中 (PID: $pid)"
        ps -p "$pid" -o pid,etime,cmd --no-headers 2>/dev/null || true
    else
        echo "❌ Odoo 未运行"
        return 1
    fi
}

do_upgrade() {
    local module="$1"
    if [ -z "$module" ]; then
        echo "用法: $0 upgrade <module_name>"
        return 1
    fi
    local module_path="/opt/odoo-dev/odoo19_custom_addons/$module"
    if [ ! -d "$module_path" ]; then
        echo "错误: 模块路径不存在: $module_path"
        return 1
    fi

    echo "🔍 [1/4] 代码质量检查..."
    local quality_ret=0
    $PYTHON /opt/odoo-dev/.qoder/scripts/code-quality-checker.py "$module_path" || quality_ret=$?
    if [ $quality_ret -ne 0 ]; then
        echo "❌ 代码质量检查失败，中止升级"
        return 1
    fi

    echo "🔍 [2/4] pylint-odoo 静态分析..."
    local pylint_ret=0
    $PYTHON -m pylint --load-plugins=pylint_odoo \
        --rcfile=/opt/odoo-dev/odoo19_custom_addons/.pylintrc \
        --disable=C0114,C0115,C0116 \
        "$module_path"/**/*.py 2>&1 | tail -5
    pylint_ret=${PIPESTATUS[0]}
    if [ $pylint_ret -ne 0 ]; then
        echo "❌ pylint-odoo 检查失败，中止升级"
        return 1
    fi

    echo "🔍 [3/4] XML 视图校验..."
    local xml_ret=0
    find "$module_path" -name '*.xml' -exec \
        $PYTHON -c "import sys,xml.etree.ElementTree as ET;[ET.parse(f) for f in sys.argv[1:]]" {} + \
        || xml_ret=$?
    if [ $xml_ret -ne 0 ]; then
        echo "❌ XML 校验失败，中止升级"
        return 1
    fi

    echo "⚡ [4/4] 性能检查..."
    local perf_ret=0
    $PYTHON /opt/odoo-dev/.qoder/scripts/performance-analyzer.py "$module_path" || perf_ret=$?
    if [ $perf_ret -ne 0 ]; then
        echo "❌ 性能检查失败，中止升级"
        return 1
    fi

    local pid=$(get_pid)
    if [ -n "$pid" ]; then
        do_stop
    fi
    echo "升级模块: $module ..."
    $ODOO_BIN -c "$CONF" -d "$DB" --stop-after-init -u "$module" 2>&1 | tail -10
    local ret=${PIPESTATUS[0]}
    if [ $ret -eq 0 ]; then
        echo "✅ 升级成功（三层门禁全部通过）"
        do_start
    else
        echo "❌ 升级失败 (退出码: $ret)"
        return 1
    fi
}

case "${1:-}" in
    start)
        do_start
        ;;
    stop)
        do_stop
        ;;
    restart)
        do_stop
        do_start
        ;;
    status)
        do_status
        ;;
    upgrade)
        do_upgrade "$2"
        ;;
    *)
        echo "用法: $0 {start|stop|restart|status|upgrade <module>}"
        exit 1
        ;;
esac
