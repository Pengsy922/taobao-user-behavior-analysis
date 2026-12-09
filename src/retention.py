"""留存计算：Cohort 分群留存矩阵。"""

import numpy as np
import pandas as pd


def cohort_retention(df, n_periods=8, anchor='2017-12-03'):
    """按用户首购日分群，返回 cohort × 日 的留存率矩阵（行=首购日，列=第N天）。

    留存定义：该 cohort 用户在首购后第 N 天仍有任意行为（可改为"仍有购买"）。
    anchor: 数据窗口最后一天。超过各 cohort 观察窗口的格子置为 NaN，
            避免未成熟 cohort 的 0 稀释平均值。
    """
    buy = df[df['behavior_type'] == 'buy']
    first_buy = buy.groupby('user_id')['date'].min().rename('first_buy_date')
    d = df.merge(first_buy, on='user_id')
    d['cohort'] = d['first_buy_date'].dt.to_period('D')
    d['period'] = ((d['date'].dt.to_period('D') - d['cohort']).apply(lambda x: x.n))

    cohort_size = d.groupby('cohort')['user_id'].nunique()
    active = (d[d['period'] < n_periods]
              .groupby(['cohort', 'period'])['user_id'].nunique()
              .unstack(fill_value=0))
    ret = active.div(cohort_size, axis=0)

    # 未成熟 cohort（首购日 + period 超过数据末日）的格子置 NaN，不参与平均
    for c in ret.index:
        max_p = (pd.Timestamp(anchor) - c.to_timestamp()).days
        ret.loc[c, ret.columns[ret.columns > max_p]] = np.nan
    return ret