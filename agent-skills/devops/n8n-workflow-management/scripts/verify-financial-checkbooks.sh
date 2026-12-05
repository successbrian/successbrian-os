#!/bin/bash
# Verify Financial Checkbook System Deployment

echo "=== Stream Budgets ==="
psql -h 127.0.0.1 -U successbrian -d ecosystem_central -c "
SELECT system_key, stream_group, monthly_budget, alert_threshold_pct, hard_limit
FROM public.stream_budgets
ORDER BY system_key, stream_group;"

echo ""
echo "=== Money Flow Gates ==="
psql -h 127.0.0.1 -U successbrian -d ecosystem_central -c "
SELECT gate_key, gate_name, gate_type, threshold, unit, status
FROM public.money_flow_gates
WHERE gate_key IN (
  'hw_sourcing_hard_limit','hw_processing_hard_limit','ap_evergreen_hard_limit',
  'crypto_spot_loss_limit','crypto_futures_approval','crypto_large_trade'
)
ORDER BY gate_key;"

echo ""
echo "=== Stream Balances (MV) ==="
psql -h 127.0.0.1 -U successbrian -d ecosystem_central -c "
SELECT system, stream_group, total_income, total_expenses, net_balance, monthly_budget
FROM public.stream_balances
WHERE system IN ('hardware_ecosystem','affiliate_partnerships','trading_desk','content_audience')
ORDER BY system, stream_group;"

echo ""
echo "=== Crypto Tax Tables ==="
psql -h 127.0.0.1 -U successbrian -d ecosystem_central -c "
SELECT 'crypto_tax_lots' as table_name, COUNT(*) FROM public.crypto_tax_lots
UNION ALL
SELECT 'crypto_disposals', COUNT(*) FROM public.crypto_disposals;"

echo ""
echo "=== Checkbook Transfers ==="
psql -h 127.0.0.1 -U successbrian -d ecosystem_central -c "
SELECT * FROM public.checkbook_transfers LIMIT 5;"

echo ""
echo "=== Financial Checkbook Goals (Initiative 15) ==="
psql -h 127.0.0.1 -U successbrian -d ecosystem_central -c "
SELECT id, title, priority, status FROM public.goals
WHERE initiative_id = 15 AND (title ILIKE '%financ%' OR title ILIKE '%checkbook%' OR title ILIKE '%budget%' OR title ILIKE '%balance%' OR title ILIKE '%crypto%' OR title ILIKE '%revenue%')
ORDER BY id;"