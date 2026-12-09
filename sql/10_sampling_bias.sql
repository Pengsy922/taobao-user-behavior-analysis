-- ============================================================
-- 10 · 采样偏差校验
-- 用途：将本地采样的关键统计量与数据集官方口径对比，验证采样无显著偏差
-- 官方口径：约 1 亿条行为 / 100 万用户 / 人均约 100 条
-- 本地采样（清洗后）：约 199 万条 / 2 万用户
-- 依赖视图：events
-- ============================================================
SELECT
    COUNT(*)                                  AS 行为量,
    COUNT(DISTINCT user_id)                   AS 用户数,
    ROUND(1.0 * COUNT(*) / COUNT(DISTINCT user_id), 1) AS 人均行为数,
    ROUND(1.0 * SUM(CASE WHEN behavior_type = 'pv'   THEN 1 ELSE 0 END) / COUNT(*), 4) AS 点击占比,
    ROUND(1.0 * SUM(CASE WHEN behavior_type = 'cart' THEN 1 ELSE 0 END) / COUNT(*), 4) AS 加购占比,
    ROUND(1.0 * SUM(CASE WHEN behavior_type = 'buy'  THEN 1 ELSE 0 END) / COUNT(*), 4) AS 购买占比
FROM events;
-- 校验标准：人均行为数 ≈ 100、点击占比 ≈ 0.88~0.90 即为采样无显著偏差
