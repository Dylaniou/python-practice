"""入口：读取数据 → 统计 → 打印结果。

运行方式（在项目根目录下）：python src/main.py
"""

from pathlib import Path

from analyzer import highest_avg_order_amount_city, load_sales, total_amount_by_key
from analyzer_pd import daily_total_amount as daily_total_amount_pd
from analyzer_pd import highest_avg_order_amount_city as highest_avg_order_amount_city_pd
from analyzer_pd import load_sales as load_sales_pd
from analyzer_pd import total_amount_by_key as total_amount_by_key_pd
from chart import bar_charts, dashboard, line_chart
from exporter import export_json, export_points_csv, export_totals_csv
from report import build_report
from sales_comment import generate_review

# __file__ 是当前脚本路径；上跳两层到项目根，再进 data 目录。
# 对比 Java：没有 ClassLoader.getResource 那套，路径就用 Path 拼，直观。
ROOT = Path(__file__).resolve().parent.parent  # 项目根
DATA_FILE = ROOT / "data" / "sales.csv"


def show(title: str, totals: dict[str, float]) -> None:
    """打印统计结果，按销售额排序。"""
    print(title)
    for name, total in sorted(totals.items(), key=lambda kv: kv[1], reverse=True):
        print(f"{name}: {total:>10,.0f}")


def main() -> None:
    rows = load_sales(DATA_FILE)
    print(f"共读取 {len(rows)} 条订单")
    totals_by_city = total_amount_by_key(rows, "city")
    show("按城市汇总销售额", totals_by_city)
    totals_by_product = total_amount_by_key(rows, "product")
    show("按产品汇总销售额", totals_by_product)
    print(f"平均单笔订单金额最高的城市是 {highest_avg_order_amount_city(rows)}")
    df = load_sales_pd(DATA_FILE)
    totals_by_city = total_amount_by_key_pd(df, "city")
    show("按城市汇总销售额_pd", totals_by_city)
    totals_by_product = total_amount_by_key_pd(df, "product")
    show("按产品汇总销售额_pd", totals_by_product)
    best_avg_city = highest_avg_order_amount_city_pd(df)
    print(f"平均单笔订单金额最高的城市是_pd {best_avg_city}")

    # 每天销售额：先按日期汇总，再转成「(日期, 销售额)」列表喂给展示/导出层
    # 日期一律用 YYYY-MM-DD：points 会进 CSV / JSON，丢了年份就是丢数据，跨年必错
    daily = daily_total_amount_pd(df)
    points = [(day.strftime("%Y-%m-%d"), total) for day, total in daily.items()]

    # 画图：并排柱状图 + 折线图
    bar_charts(
        [
            ("按城市汇总销售额_pd", totals_by_city, "城市"),
            ("按产品汇总销售额_pd", totals_by_product, "产品"),
        ],
        ROOT / "charts" / "overview.png",
    )
    line_chart(
        "每日销售额趋势",
        points,
        ROOT / "charts" / "daily_trend.png",
        xlabel="日期",
        ylabel="销售额",
    )

    # 合并成一张 2×2 dashboard（右下角是摘要卡）
    total_sales = sum(totals_by_city.values())
    summary = [
        ("总销售额", f"{total_sales:,.0f}"),
        ("最佳城市", max(totals_by_city.items(), key=lambda kv: kv[1])[0]),
        ("最佳产品", max(totals_by_product.items(), key=lambda kv: kv[1])[0]),
        ("平均单笔最高城市", best_avg_city),
    ]
    dashboard(
        totals_by_city,
        totals_by_product,
        points,
        summary=summary,
        out_path=ROOT / "charts" / "dashboard.png",
    )

    # 把统计结果导出到 output/（CSV 给 Excel 看，JSON 给程序/前端读）
    output_dir = ROOT / "output"
    export_totals_csv(totals_by_city, output_dir / "totals_by_city.csv", name_header="城市")
    export_totals_csv(totals_by_product, output_dir / "totals_by_product.csv", name_header="产品")
    export_points_csv(points, output_dir / "daily_trend.csv", x_header="日期")
    export_json(
        {
            "总销售额": total_sales,
            "平均单笔最高城市": best_avg_city,
            "按城市": totals_by_city,
            "按产品": totals_by_product,
            "每日销售额": dict(points),
        },
        output_dir / "summary.json",
    )

    # 一键收尾：AI 点评（要联网调模型，失败不拖垮已生成的东西）→ 拼 HTML 报告
    print("\n正在请模型点评数据……")
    try:
        review = generate_review(df)
        print(f"AI 点评已生成：{ROOT / 'output' / 'ai_review.json'}（{len(review)} 个板块）")
    except Exception as err:  # 外部服务不可用时跳过，报告照出，只是没有 AI 区块
        print(f"AI 点评失败（{type(err).__name__}），已跳过：{err}")

    print(f"已生成报告：{build_report(df)}")


if __name__ == "__main__":
    main()
