-- ============================================================
-- 06 · 首购用户留存矩阵（Cohort × D+N）
-- 用途：按首购日分群，观察首购后第 N 天仍有任意行为的用户占比
-- 口径说明：留存 = 仍有任意行为；数据窗口 9 天，观察上限 D8
-- 依赖视图：events
-- ============================================================
WITH first_buy AS (
    SELECT user_id, MIN(date) AS first_buy_date
    FROM events
    WHERE behavior_type = 'buy'
    GROUP BY user_id
),
d AS (
    SELECT e.user_id, f.first_buy_date,
           CAST(julianday(e.date) - julianday(f.first_buy_date) AS INT) AS period
    FROM events e
    JOIN first_buy f ON e.user_id = f.user_id
),
cohort_size AS (
    SELECT first_buy_date, COUNT(DISTINCT user_id) AS size
    FROM d
    WHERE period = 0
    GROUP BY 1
)
SELECT
    d.first_buy_date               AS 首购日,
    d.period                       AS 首购后第N天,
    COUNT(DISTINCT d.user_id)      AS 活跃用户数,
    ROUND(1.0 * COUNT(DISTINCT d.user_id) / c.size, 4) AS 留存率
FROM d
JOIN cohort_size c ON d.first_buy_date = c.first_buy_date
WHERE d.period >= 0 AND d.period <= 8
GROUP BY 1, 2
ORDER BY 1, 2;
