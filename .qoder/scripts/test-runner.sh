#!/bin/bash
# Odoo 19 自动化测试运行器
# 用途：执行模块测试并生成覆盖率报告

set -e

MODULE_NAME="${1}"
DB_NAME="${2:-odoo19}"
ODOO_BIN="/opt/odoo-dev/odoo/odoo-bin"
ODOO_CONF="/opt/odoo-dev/odoo19-dev.conf"
VENV_PYTHON="/opt/odoo-dev/.venv/bin/python"

echo "🧪 [自动化测试运行器]"
echo "模块: $MODULE_NAME"
echo "数据库: $DB_NAME"

# 1. 运行单元测试
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "步骤 1: 执行单元测试"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"

$VENV_PYTHON $ODOO_BIN -c $ODOO_CONF \
    -u $MODULE_NAME \
    -d $DB_NAME \
    --test-enable \
    --test-tags /$MODULE_NAME \
    --stop-after-init \
    2>&1 | tee /tmp/test_output.log

# 2. 分析测试结果
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "步骤 2: 分析测试结果"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"

PASS_COUNT=$(grep -c "^test_" /tmp/test_output.log || echo "0")
FAIL_COUNT=$(grep -c "FAILED" /tmp/test_output.log || echo "0")
ERROR_COUNT=$(grep -c "ERROR" /tmp/test_output.log || echo "0")

echo "✓ 通过测试: $PASS_COUNT"
echo "✗ 失败测试: $FAIL_COUNT"
echo "⚠ 错误: $ERROR_COUNT"

# 3. 提取失败测试详情
if [ "$FAIL_COUNT" -gt 0 ] || [ "$ERROR_COUNT" -gt 0 ]; then
    echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
    echo "失败测试详情："
    echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
    grep -A 10 "FAILED\|ERROR" /tmp/test_output.log
fi

# 4. 生成报告
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "步骤 3: 生成测试报告"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"

REPORT_FILE="/tmp/test_report_$MODULE_NAME.json"

cat > $REPORT_FILE <<EOF
{
    "module": "$MODULE_NAME",
    "database": "$DB_NAME",
    "timestamp": "$(date -Iseconds)",
    "results": {
        "passed": $PASS_COUNT,
        "failed": $FAIL_COUNT,
        "errors": $ERROR_COUNT,
        "total": $((PASS_COUNT + FAIL_COUNT + ERROR_COUNT))
    },
    "status": "$([ "$FAIL_COUNT" -eq 0 ] && [ "$ERROR_COUNT" -eq 0 ] && echo 'PASS' || echo 'FAIL')"
}
EOF

echo "报告已生成: $REPORT_FILE"

# 5. 返回状态码
if [ "$FAIL_COUNT" -eq 0 ] && [ "$ERROR_COUNT" -eq 0 ]; then
    echo "✅ 所有测试通过"
    exit 0
else
    echo "❌ 测试失败，需要修复"
    exit 1
fi