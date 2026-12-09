"""留存计算：Cohort 分群留存矩阵。"""


def cohort_retention(df, n_periods=8):
    """按用户首购周分群，返回 cohort × 周 的留存率矩阵（行=首购周，列=第N周）。

    留存定义：该 cohort 用户在首购后第 N 周仍有任意行为（或可自行改为"有购买行为"）。
    """
    buy = df[df['behavior_type'] == 'buy']
    first_buy = buy.groupby('user_id')['date'].min().rename('first_buy_date')
    d = df.merge(first_buy, on='user_id')
    d['cohort'] = d['first_buy_date'].dt.to_period('D')
    d['period'] = ((d['date'].dt.to_period('D') - d['cohort']).apply(lambda x: x.n))

    cohort_size = d.groupby('cohort')['user_id'].nunique()
    active = d[d['period'] < n_periods].groupby(['cohort', 'period'])['user_id'].nunique().unstack(fill_value=0)
    return active.div(cohort_size, axis=0)
