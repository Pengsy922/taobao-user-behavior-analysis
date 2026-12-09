-- ============================================================
-- 04 · 转化漏斗（Session 口径）
-- 用途：以"会话是否包含该行为"计数，更接近真实转化旅程；
--       与 UV 口径对比可量化重度用户对指标的放大效应
-- 依赖视图：events（含 session_id，30 分钟不活动切分）
-- ============================================================
WITH stage AS (
    SELECT behavior_type, COUNT(DISTINCT session_id) AS sessions
    FROM events
    GROUP BY behavior_type
)
SELECT
    behavior_type AS 行为类型,
    sessions      AS 会话数,
    ROUND(1.0 * sessions / LAG(sessions) OVER (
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
