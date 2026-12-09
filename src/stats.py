"""AB 实验统计评估工具。"""

import numpy as np
from scipy import stats


def required_sample_size(p, mde, alpha=0.05, power=0.8):
    """两比例检验所需每组样本量。

    p: 基准转化率；mde: 最小可检测提升（绝对值）。
    """
    z_a = stats.norm.ppf(1 - alpha / 2)
    z_b = stats.norm.ppf(power)
    p2 = p + mde
    return int(np.ceil(
        (z_a + z_b) ** 2 * (p * (1 - p) + p2 * (1 - p2)) / mde ** 2))


def srm_check(n_control, n_treatment, p=0.5, alpha=0.05):
    """样本比率不匹配检验（SRM）。返回 (是否通过, 卡方统计量, p值)。"""
    n = n_control + n_treatment
    chi2 = stats.chisquare([n_control, n_treatment], f_exp=[n * p, n * (1 - p)])
    return chi2.pvalue > alpha, chi2.statistic, chi2.pvalue


def two_prop_test(x_control, n_control, x_treatment, n_treatment):
    """两比例 z 检验。返回 (差值, 95%置信区间, p值)。"""
    p1, p2 = x_treatment / n_treatment, x_control / n_control
    diff = p1 - p2
    se = np.sqrt(p1 * (1 - p1) / n_treatment + p2 * (1 - p2) / n_control)
    ci = (diff - 1.96 * se, diff + 1.96 * se)
    z = diff / se
    pvalue = 2 * (1 - stats.norm.cdf(abs(z)))
    return diff, ci, pvalue
