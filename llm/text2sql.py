"""Text-to-SQL 模块：自然语言 → SQL → SQLite 执行。

设计原则：LLM 只负责"翻译"，数据执行永远走本地 SQLite，
结果 100% 来自真实数据（避免 LLM 直接编答案）。
"""
import os, re
import sqlite3
import pandas as pd
from openai import OpenAI

# ---------- 1. prompt：schema 注入 + 口径规则（Text-to-SQL 的核心手艺） ----------
SCHEMA_PROMPT = """你是一名电商数据分析师。SQLite 数据库中有一张表 events：

- user_id INTEGER      用户ID
- item_id INTEGER      商品ID
- category_id INTEGER  类目ID
- behavior_type TEXT   行为类型，取值 'pv'(点击)/'fav'(收藏)/'cart'(加购)/'buy'(购买)
- timestamp INTEGER    行为时间（Unix秒，UTC时区）
- date TEXT            行为日期，格式 'YYYY-MM-DD'，范围 2017-11-25 ~ 2017-12-03
- session_id TEXT      会话ID（同一用户相邻行为间隔>30分钟则切分为新会话）

生成 SQL 的规则：
1. 只输出一条 SELECT 语句，不要任何解释
2. 统计"人数/用户数"必须 COUNT(DISTINCT user_id)，不要 COUNT(*)
3. 北京时间小时：strftime('%H', datetime(timestamp, 'unixepoch', '+8 hours'))
4. 首购日 = 每个 user_id 的 MIN(date) WHERE behavior_type='buy'
5. 留存率 = 首购后第N天仍有任意行为的用户数 / 首购用户数
6. 比例/占比一律用小数形式输出（如 0.8958），不要乘 100
"""

# ---------- 2. few-shot：给 LLM 的"例题"（问题 → 标准SQL） ----------
FEWSHOT = [
    ("哪个类目的加购人数最多？",
     "SELECT category_id, COUNT(DISTINCT user_id) AS cart_users FROM events "
     "WHERE behavior_type='cart' GROUP BY category_id ORDER BY cart_users DESC LIMIT 1"),
    ("每天的DAU是多少？",
     "SELECT date, COUNT(DISTINCT user_id) AS dau FROM events GROUP BY date ORDER BY date"),
    ("四种行为类型各占多少比例？（小数形式，保留4位）",
     "SELECT behavior_type, ROUND(1.0*COUNT(*)/SUM(COUNT(*)) OVER(), 4) AS share "
     "FROM events GROUP BY behavior_type ORDER BY COUNT(*) DESC"),
]

# ---------- 3. LLM 客户端（OpenAI 兼容接口：DeepSeek / Kimi 均可） ----------
client = OpenAI(
    api_key=os.environ["LLM_API_KEY"],
    base_url=os.environ.get("LLM_BASE_URL", "https://api.deepseek.com"),
)
MODEL = os.environ.get("LLM_MODEL", "deepseek-chat")


def question_to_sql(q: str) -> str:
    """自然语言 → SQL（翻译层）"""
    messages = [{"role": "system", "content": SCHEMA_PROMPT}]
    for qq, sql in FEWSHOT:
        messages += [{"role": "user", "content": qq},
                     {"role": "assistant", "content": sql}]
    messages.append({"role": "user", "content": q})
    resp = client.chat.completions.create(model=MODEL, messages=messages,
                                          temperature=0, timeout=90)
    text = resp.choices[0].message.content
    m = re.search(r"```sql\s*(.*?)```", text, re.S) or re.search(r"(SELECT.*?);", text, re.S | re.I)
    sql = (m.group(1) if m else text).strip().rstrip(";")
    return sql


def run_sql(sql: str, db: str) -> tuple:
    """执行层：永远走本地 SQLite。返回 (DataFrame, 错误信息)"""
    con = sqlite3.connect(db)
    try:
        return pd.read_sql(sql, con), None
    except Exception as e:
        return None, str(e)
    finally:
        con.close()


def ask(q: str, db: str = "../data/taobao.db") -> tuple:
    """完整流程：提问 → 生成SQL → 执行 → (sql, 结果表, 错误)"""
    sql = question_to_sql(q)
    df, err = run_sql(sql, db)
    return sql, df, err
