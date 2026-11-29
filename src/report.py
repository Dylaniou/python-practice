"""把统计结果 + AI 点评拼成一个自包含的 HTML 报告（单个文件，双击即可看）。

运行方式（在项目根目录下）：python src/report.py
产物：output/sales_report.html
"""

import json
from datetime import datetime
from pathlib import Path

from analyzer_pd import (
    daily_total_amount,
    date_span,
    highest_avg_order_amount_city,
    load_sales,
    total_amount_by_key,
)

ROOT = Path(__file__).resolve().parent.parent  # 项目根
DATA_FILE = ROOT / "data" / "sales.csv"
REVIEW_FILE = ROOT / "output" / "ai_review.json"
OUT_FILE = ROOT / "output" / "sales_report.html"
# 同一份报告再写一份到 docs/：Cloudflare Pages 只能读 Git 仓库里的文件，
# 而 output/ 被 .gitignore 忽略了，所以 docs/index.html 是唯一入库的报告副本
PAGES_FILE = ROOT / "docs" / "index.html"

# 样式全部内联写死，不引用任何外部文件/网络资源，所以这一个 html 文件能直接分享
CSS = """
* { box-sizing: border-box; }
body {
  margin: 0; padding: 40px 24px; background: #f5f7fa; color: #1f2933;
  font-family: -apple-system, "Microsoft YaHei", "PingFang SC", sans-serif;
}
.wrap { max-width: 880px; margin: 0 auto; }
h1 { font-size: 26px; margin: 0 0 4px; }
.sub { color: #7b8794; font-size: 13px; margin-bottom: 28px; }
.cards {
  display: grid; grid-template-columns: repeat(auto-fit, minmax(160px, 1fr));
  gap: 14px; margin-bottom: 28px;
}
.card {
  background: #fff; border-radius: 10px; padding: 16px 18px;
  box-shadow: 0 1px 3px rgba(15, 23, 42, .08);
}
.card .k { color: #7b8794; font-size: 12px; margin-bottom: 6px; }
.card .v { font-size: 22px; font-weight: 600; color: #1f4e79; }
section {
  background: #fff; border-radius: 10px; padding: 20px 22px; margin-bottom: 18px;
  box-shadow: 0 1px 3px rgba(15, 23, 42, .08);
}
h2 { font-size: 16px; margin: 0 0 16px; padding-left: 10px; border-left: 4px solid #4C9BE8; }
.row { display: flex; align-items: center; gap: 12px; margin-bottom: 10px; }
.label { width: 92px; font-size: 13px; color: #52606d; flex: none; }
.track { flex: 1; height: 20px; background: #eef2f7; border-radius: 6px; overflow: hidden; }
.bar {
  display: block; height: 100%; border-radius: 6px;
  background: linear-gradient(90deg, #4C9BE8, #6fb5f2);
}
.value {
  width: 90px; text-align: right; font-size: 13px;
  font-variant-numeric: tabular-nums; color: #1f2933;
}
.review li { margin-bottom: 6px; font-size: 14px; line-height: 1.6; }
.review h3 { font-size: 14px; margin: 16px 0 8px; color: #1f4e79; }
.review h3:first-child { margin-top: 0; }
.empty { color: #9aa5b1; font-size: 13px; }
"""


def _bar_rows(totals: dict[str, float], sort: bool = True) -> str:
    """把 {名称: 数值} 渲染成一组横向条形行，最长的那条铺满。

    sort=True 按金额降序（城市/产品）；sort=False 保持原顺序（日期必须按时间排）。
    """
    max_value = max(totals.values())
    items = sorted(totals.items(), key=lambda kv: kv[1], reverse=True) if sort else totals.items()
    rows = []
    for name, value in items:
        width = value / max_value * 100
        rows.append(
            f'<div class="row"><span class="label">{name}</span>'
            f'<span class="track"><span class="bar" style="width:{width:.1f}%"></span></span>'
            f'<span class="value">{value:,.0f}</span></div>'
        )
    return "\n".join(rows)


def _review_html() -> str:
    """AI 点评区块：没有 ai_review.json 就显示一句提示。"""
    if not REVIEW_FILE.exists():
        return '<p class="empty">还没有 AI 点评。先运行 python src/sales_comment.py 生成。</p>'
    review = json.loads(REVIEW_FILE.read_text(encoding="utf-8"))
    blocks = []
    for section, items in review.items():
        lis = "".join(f"<li>{item}</li>" for item in items)
        blocks.append(f"<h3>{section}</h3><ul>{lis}</ul>")
    return "\n".join(blocks)


def build_report(df) -> Path:
    """生成 HTML 报告并返回产物路径（独立成函数，方便 main.py 一键调用）。"""
    by_city = total_amount_by_key(df, "city")
    by_product = total_amount_by_key(df, "product")
    daily = daily_total_amount(df)
    first, last = date_span(df)
    total_sales = sum(by_city.values())
    best_city = max(by_city.items(), key=lambda kv: kv[1])[0]
    best_product = max(by_product.items(), key=lambda kv: kv[1])[0]

    cards = [
        ("总销售额", f"{total_sales:,.0f}"),
        ("订单数", f"{len(df)}"),
        ("最佳城市", best_city),
        ("最佳产品", best_product),
        ("平均单笔最高城市", highest_avg_order_amount_city(df)),
    ]
    cards_html = "\n".join(
        f'<div class="card"><div class="k">{key}</div><div class="v">{value}</div></div>'
        for key, value in cards
    )

    html = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>销售分析报告</title>
<style>{CSS}</style>
</head>
<body>
<div class="wrap">
  <h1>销售分析报告</h1>
  <div class="sub">数据源：data/sales.csv ｜ 数据范围：{first} 至 {last}
    ｜ 生成时间：{datetime.now():%Y-%m-%d %H:%M}</div>

  <div class="cards">
    {cards_html}
  </div>

  <section>
    <h2>按城市销售额</h2>
    {_bar_rows(by_city)}
  </section>

  <section>
    <h2>按产品销售额</h2>
    {_bar_rows(by_product)}
  </section>

  <section>
    <h2>每日销售额</h2>
    {_bar_rows({f"{day:%Y-%m-%d}": float(amount) for day, amount in daily.items()}, sort=False)}
  </section>

  <section class="review">
    <h2>AI 点评</h2>
    {_review_html()}
  </section>
</div>
</body>
</html>
"""

    OUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    OUT_FILE.write_text(html, encoding="utf-8")
    PAGES_FILE.parent.mkdir(parents=True, exist_ok=True)
    PAGES_FILE.write_text(html, encoding="utf-8")
    return OUT_FILE


def main() -> None:
    df = load_sales(DATA_FILE)
    print(f"已生成：{build_report(df)}")


if __name__ == "__main__":
    main()
