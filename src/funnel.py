"""漏斗计算：支持 UV 口径与 Session 口径。

UV 口径：每个阶段统计去重用户数，回答"有多少人做过该行为"。
Session 口径：依赖行为序列切分（见 notebooks/01 中 session_id 的构造），
回答"有多少段购物流程到达该阶段"，更接近真实转化路径。
"""


def funnel_by_uv(df, stages=('pv', 'fav', 'cart', 'buy')):
    """UV 口径漏斗：返回每阶段的独立用户数及相对上一阶段的转化率。"""
    n = {s: df.loc[df['behavior_type'] == s, 'user_id'].nunique() for s in stages}
    out = [{'stage': s, 'users': n[s],
            'conv_from_prev': (n[s] / n[stages[i - 1]] if i > 0 else 1.0)}
           for i, s in enumerate(stages)]
    return out


def funnel_by_session(df, stages=('pv', 'fav', 'cart', 'buy')):
    """Session 口径漏斗：以 session 是否包含某阶段行为计数。"""
    sess = df.groupby('session_id')['behavior_type'].apply(set)
    n = {s: sess.apply(lambda x: s in x).sum() for s in stages}
    out = [{'stage': s, 'sessions': int(n[s]),
            'conv_from_prev': (n[s] / n[stages[i - 1]] if i > 0 else 1.0)}
           for i, s in enumerate(stages)]
    return out
