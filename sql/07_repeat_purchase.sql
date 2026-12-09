-- ============================================================
-- 07 · 复购分析
-- 用途：购买次数分层与复购率；复购率是品类运营的核心健康指标
-- 依赖视图：events
-- ============================================================
WITH buy AS (
    SELECT user_id, COUNT(*) AS buy_times
    FROM events
    WHERE behavior_type = 'buy'
    GROUP BY user_id
)
SELECT
    CASE WHEN buy_times = 1 THEN '1次'
         WHEN buy_times = 2 THEN '2次'
         ELSE '3次及以上' END AS 购买次数分层,
    COUNT(*) AS 用户数,
    ROUND(1.0 * COUNT(*) /
          (SELECT COUNT(DISTINCT user_id) FROM events WHERE behavior_type = 'buy'), 4) AS 占比
FROM buy
GROUP BY 1
ORDER BY MIN(buy_times);
