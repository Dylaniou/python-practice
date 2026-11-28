"""小应用：读销售数据 → 让模型给出结构化点评（JSON）→ 打印并导出到 output/。

运行方式（在项目根目录下）：python src/sales_comment.py
"""

import json
from pathlib import Path

from analyzer_pd import daily_total_amount, date_span, load_sales, total_amount_by_key
from exporter import export_json
from llm import chat

ROOT = Path(__file__).resolve().parent.parent  # 项目根
DATA_FILE = ROOT / "data" / "sales.csv"
REVIEW_FILE = ROOT / "output" / "ai_review.json"

# 让模型只吐 JSON：在 system 里把"格式"讲清楚
SYSTEM_PROMPT = (
    "你是数据分析师。只输出一个 JSON 对象，不要任何解释、不要代码块标记。"
    '格式：{"亮点": ["..."], "风险": ["..."], "建议": ["..."]}，每项 1-3 条，用中文。'
)


def build_summary_text(df) -> str:
    """把统计结果拼成一段给模型看的中文文本（纯数据，不涉及 LLM）。"""
    by_city = total_amount_by_key(df, "city")
    by_product = total_amount_by_key(df, "product")
    daily = daily_total_amount(df)
    first, last = date_span(df)
    lines = [
        "以下是某店铺的销售统计，请点评。",
        f"数据日期范围：{first} 至 {last}",
        "按城市销售额：" + "，".join(f"{name} {amount:.0f}" for name, amount in by_city.items()),
        "按产品销售额：" + "，".join(f"{name} {amount:.0f}" for name, amount in by_product.items()),
        "每日销售额：" + "，".join(f"{day:%Y-%m-%d} {amount:.0f}" for day, amount in daily.items()),
    ]
    return "\n".join(lines)


def generate_review(df) -> dict:
    """让模型点评销售数据，导出 output/ai_review.json，并返回解析好的 dict。

    独立成函数是为了能被 main.py 复用（一键出报告时直接调用）。
    """
    prompt = build_summary_text(df)
    # response_format={"type": "json_object"} 是 OpenAI 的"结构化输出"开关，让模型只回 JSON
    raw = chat(
        [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": prompt},
        ],
        response_format={"type": "json_object"},
    )
    review = json.loads(raw)  # JSON 文本 → dict，程序可以直接取字段
    export_json(review, REVIEW_FILE)
    return review


def main() -> None:
    df = load_sales(DATA_FILE)
    review = generate_review(df)
    print("—— 模型点评（结构化）——")
    for section, items in review.items():
        print(f"【{section}】")
        for item in items:
            print(f"  - {item}")
    print(f"\n已导出：{REVIEW_FILE}")


if __name__ == "__main__":
    main()
