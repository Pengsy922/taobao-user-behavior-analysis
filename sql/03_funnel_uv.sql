-- ============================================================
-- 03 · 转化漏斗（UV 口径）
-- 用途：各阶段去重用户数与层级转化率；层级转化率 >100% 说明路径非严格串联
-- 依赖视图：events
-- ============================================================
WITH stage AS (
    SELECT behavior_type, COUNT(DISTINCT user_id) AS users
    FROM events
    GROUP BY behavior_type
)
SELECT
    behavior_type AS 行为类型,
    users         AS 去重用户数,
    ROUND(1.0 * users / LAG(users) OVER (
        ORDER BY CASE behavior_type
                     WHEN 'pv'   THEN 1
                     WHEN 'fav'  THEN 2
                     WHEN 'cart' THEN 3
                     ELSE 4 END), 4) AS 相对上一级转化率
FROM stage
ORDER BY CASE behavior_type
             WHEN 'pv'   THEN 1
             WHEN 'fav'  THEN 2
             WHEN 'cart' THEN 3
             ELSE 4 END;
