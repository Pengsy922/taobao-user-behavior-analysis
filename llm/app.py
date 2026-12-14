"""Gradio 前端：电商数据智能问答（Text-to-SQL）

运行前必须设置环境变量：
    set LLM_API_KEY=你的key
启动：
    D:\\Anaconda3\\anaconda3\\python.exe app.py
浏览器自动打开 http://127.0.0.1:7860
"""
import os

# 先检查 Key 再导入模块（text2sql 在 import 时就会初始化客户端）
if not os.environ.get("LLM_API_KEY"):
    print("错误：未设置环境变量 LLM_API_KEY，请先执行  set LLM_API_KEY=你的key")
    raise SystemExit(1)

import gradio as gr
from text2sql import question_to_sql, run_sql

DB = "../data/taobao.db"

EXAMPLES = [
    "哪个类目的加购人数最多？",
    "每天的DAU是多少？",
    "首购用户的次日留存率是多少（保留4位小数）？",
    "Session口径的整体购买转化率是多少？",
    "购买过至少2次的复购用户有多少人？",
]


def answer(q: str):
    """提问 → 生成SQL → 执行 → 三路输出：SQL代码 / 结果表 / 状态说明"""
    if not q.strip():
        return "", None, "请输入问题"
    try:
        sql = question_to_sql(q)
    except Exception as e:
        return "", None, f"LLM 调用失败：{str(e)[:200]}"
    df, err = run_sql(sql, DB)
    if err:
        return sql, None, f"SQL 执行失败：{err[:200]}\n（已生成 SQL 见上方，可人工排查）"
    return sql, df, f"查询成功，返回 {len(df)} 行"


with gr.Blocks(title="电商数据智能问答") as demo:
    gr.Markdown(
        "# 电商数据智能问答\n"
        "自然语言提问 → LLM 生成 SQL → 本地 SQLite 执行。**结果 100% 来自真实数据**"
        "（LLM 只做翻译，不接触数据）。"
    )
    with gr.Row():
        q_in = gr.Textbox(
            label="用中文提问",
            placeholder="例如：哪个类目的加购人数最多？",
            scale=4,
        )
        btn = gr.Button("查询", variant="primary", scale=1)

    status = gr.Markdown()
    sql_out = gr.Code(label="生成的 SQL", language="sql")
    df_out = gr.Dataframe(label="查询结果", interactive=False)

    btn.click(answer, inputs=q_in, outputs=[sql_out, df_out, status])
    q_in.submit(answer, inputs=q_in, outputs=[sql_out, df_out, status])

    gr.Examples(EXAMPLES, inputs=q_in, label="示例问题")

# share=False：仅本机可访问。切勿改 True——公网链接会让任何人用你的 API Key 烧钱
demo.launch(share=False)
