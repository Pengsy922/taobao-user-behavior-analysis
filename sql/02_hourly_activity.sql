-- ============================================================
-- 02 · 24 小时活跃分布
-- 用途：识别用户活跃时段，支撑 push/活动的投放时段决策
-- 口径说明：时间戳为 Unix 秒（UTC），+8 小时换算为北京时间
-- 依赖视图：events
-- ============================================================
SELECT
    strftime('%H', datetime(timestamp, 'unixepoch', '+8 hours')) AS 小时,
    COUNT(*)                                                     AS 行为量,
    COUNT(DISTINCT user_id)                                      AS 活跃用户数
FROM events
GROUP BY 1
ORDER BY 1;
