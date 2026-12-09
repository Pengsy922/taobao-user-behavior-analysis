-- ============================================================
-- 08 · TOP 类目（按购买人数）
-- 用途：识别头部类目及购买渗透率，供资源倾斜参考
-- 依赖视图：events
-- ============================================================
SELECT
    category_id                                                          AS 类目ID,
    COUNT(DISTINCT user_id)                                              AS 触达用户数,
    COUNT(DISTINCT CASE WHEN behavior_type = 'buy' THEN user_id END)     AS 购买用户数,
    ROUND(1.0 * COUNT(DISTINCT CASE WHEN behavior_type = 'buy' THEN user_id END)
          / COUNT(DISTINCT user_id), 4)                                  AS 购买渗透率
FROM events
GROUP BY 1
ORDER BY 购买用户数 DESC
LIMIT 10;
