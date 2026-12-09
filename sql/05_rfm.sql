-- ============================================================
-- 05 · 用户价值分层（RF 模型）
-- 口径说明：本数据集无金额字段，RFM 退化为 RF 分层；
--           以购买频次代理消费力度（M），最近购买间隔衡量流失风险
-- 依赖视图：events
-- ============================================================
WITH buy AS (
    SELECT user_id,
           MAX(date)  AS last_buy_date,
           COUNT(*)   AS buy_times
    FROM events
    WHERE behavior_type = 'buy'
    GROUP BY user_id
),
rf AS (
    SELECT user_id,
           julianday('2017-12-03') - julianday(last_buy_date) AS recency_days,
           buy_times
    FROM buy
),
scored AS (
    SELECT *,
           NTILE(4) OVER (ORDER BY buy_times DESC, recency_days ASC) AS rf_quartile
    FROM rf
)
SELECT
    rf_quartile                   AS RF分层,
    COUNT(*)                      AS 用户数,
    ROUND(AVG(buy_times), 2)      AS 平均购买次数,
    ROUND(AVG(recency_days), 1)   AS 平均最近购买间隔_天
FROM scored
GROUP BY 1
ORDER BY 1;
