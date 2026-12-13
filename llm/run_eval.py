"""评估运行器：20 题标准集，自动统计 执行成功率 / 结果正确率。

用法（在 llm_text2sql/ 目录下）：
    set LLM_API_KEY=你的key          # DeepSeek 或 Kimi
    python run_eval.py
"""
import json
import sqlite3
import pandas as pd
from text2sql import ask

DB = "../data/taobao.db"   # notebook 02 执行器生成的 SQLite（events 表）


def run_gold(gold_sql: str) -> pd.DataFrame:
    con = sqlite3.connect(DB)
    try:
        return pd.read_sql(gold_sql, con)
    finally:
        con.close()


def same_result(df1, df2, tol=0.01) -> bool:
    """比较两个结果表：只比数值内容，不比对列名（别名是 LLM 的自由）。
    要求形状一致；行排序后逐格比对（数值用相对容差，其余按字符串）。"""
    import numpy as np
    if df1 is None or df2 is None or df1.shape != df2.shape:
        return False

    def rows(df):
        out = []
        for _, r in df.iterrows():
            out.append(tuple(r.values))
        return sorted(out, key=str)

    for ta, tb in zip(rows(df1), rows(df2)):
        for va, vb in zip(ta, tb):
            is_num = (isinstance(va, np.number) or isinstance(va, (int, float))) and \
                     (isinstance(vb, np.number) or isinstance(vb, (int, float)))
            if is_num and not isinstance(va, bool) and not isinstance(vb, bool):
                if abs(float(va) - float(vb)) > tol + tol * abs(float(vb)):
                    return False
            elif str(va) != str(vb):
                return False
    return True


def main():
    eval_set = json.load(open("eval_set.json", encoding="utf-8"))
    golds = {item["id"]: item["gold"] for item in eval_set}
    results = []

    for item in eval_set:
        qid, cat, q = item["id"], item["cat"], item["q"]
        try:
            sql, df, err = ask(q, DB)
        except Exception as e:
            sql, df, err = None, None, f"LLM调用失败: {e}"

        if err:
            results.append({"id": qid, "cat": cat, "ok_exec": False, "ok": False,
                            "q": q, "sql": sql, "error": err})
            print(f"[{qid:2d}] {cat} ✗ 执行失败: {err[:60]}")
        else:
            ok = same_result(df, run_gold(golds[qid]))
            results.append({"id": qid, "cat": cat, "ok_exec": True, "ok": ok,
                            "q": q, "sql": sql})
            print(f"[{qid:2d}] {cat} {'✓' if ok else '✗ 结果不符'}  {q[:30]}")
        # 每题跑完立即落盘，中断不丢结果
        json.dump(results, open("eval_results.json", "w", encoding="utf-8"),
                  ensure_ascii=False, indent=1)

    exec_rate = sum(r["ok_exec"] for r in results) / len(results)
    acc_rate = sum(r["ok"] for r in results) / len(results)
    print(f"\n===== 总结 =====")
    print(f"执行成功率: {exec_rate:.0%}   结果正确率: {acc_rate:.0%}")
    for cat in ["聚合", "趋势", "分群", "漏斗"]:
        sub = [r for r in results if r["cat"] == cat]
        print(f"  {cat}: {sum(r['ok'] for r in sub)}/{len(sub)}")

    json.dump(results, open("eval_results.json", "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    print("详细结果已存 eval_results.json（含每条生成的 SQL，用于失败分析）")


if __name__ == "__main__":
    main()
