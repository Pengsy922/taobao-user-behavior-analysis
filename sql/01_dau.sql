-- ============================================================
-- 01 · DAU 趋势
-- 用途：观察 9 天窗口内活跃规模与波动，验证双十二预热流量抬升
-- 依赖视图：events（清洗后全量行为）
-- ============================================================
SELECT
    date                                                  AS 日期,
    COUNT(DISTINCT user_id)                               AS DAU,
    COUNT(*)                                              AS 行为量,
    ROUND(COUNT(*) * 1.0 / COUNT(DISTINCT user_id), 2)    AS 人均行为数
FROM events
GROUP BY 1
ORDER BY 1;
