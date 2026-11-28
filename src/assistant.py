"""命令行问答助手：模型自己决定调用「查销售数据」的工具，再根据结果回答。

运行方式（在项目根目录下）：
    python src/assistant.py                  # 进入交互问答
    python src/assistant.py "1月3日以后各城市卖得怎么样"   # 只问一次
退出：输入 exit 或 quit
"""

import json
import sys
import threading
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from analyzer_pd import (
    daily_total_amount,
    date_span,
    filter_sales,
    highest_avg_order_amount_city,
    load_sales,
    total_amount_by_key,
)
from chart import bar_charts, line_chart
from llm import chat_raw

ROOT = Path(__file__).resolve().parent.parent  # 项目根
DATA_FILE = ROOT / "data" / "sales.csv"
CHARTS_DIR = ROOT / "charts"

# 工具背后的数据源：读一次，所有工具共用
_df = load_sales(DATA_FILE)

# 给模型的"合法取值"：直接从数据里算出来，新增城市/产品时 schema 自动跟上
_CITIES = sorted(_df["city"].unique().tolist())
_PRODUCTS = sorted(_df["product"].unique().tolist())

SYSTEM_PROMPT = (
    "你是店铺销售数据分析助手。凡是涉及具体销售数字的问题，"
    "必须先调用工具查数据，不要凭空编造。工具返回里没有的信息（比如年份、日期范围）"
    "一律不要猜，需要就再调工具确认。用户要图时调用 make_chart。回答用中文，简洁明了。"
)

MAX_TOOL_ROUNDS = 5  # 防止模型反复调工具停不下来

# matplotlib 的 pyplot 有全局状态，不是线程安全的：
# 并行执行多个工具时，画图这一步必须串行（≈ Java 里给非线程安全的单例加 synchronized）
_CHART_LOCK = threading.Lock()


# ---------- 工具层：普通 Python 函数，只能被模型「按名字 + JSON 参数」间接触发 ----------
# 参数约定：日期 "YYYY-MM-DD"，city / product 是中文名，全部可省略；多个条件是「与」的关系。


def _subset(
    start_date: str | None = None,
    end_date: str | None = None,
    city: str | None = None,
    product: str | None = None,
):
    """按条件筛出子集；筛空了就报错，让模型知道"这个组合没数据"。"""
    sub = filter_sales(_df, start_date, end_date, city, product)
    if sub.empty:
        raise ValueError("没有符合条件的订单（请检查日期 / 城市 / 产品）")
    return sub


def sales_summary(
    start_date: str | None = None,
    end_date: str | None = None,
    city: str | None = None,
    product: str | None = None,
) -> dict:
    """整体概览：订单数、总销售额、平均单笔最高的城市、数据日期范围。"""
    sub = _subset(start_date, end_date, city, product)
    total = (sub["amount"] * sub["quantity"]).sum()
    first, last = date_span(sub)  # 主动把年份交出去，模型就不用猜
    return {
        "订单数": int(len(sub)),
        "总销售额": round(float(total), 2),
        "平均单笔最高城市": highest_avg_order_amount_city(sub),
        "数据日期范围": f"{first} 至 {last}",
    }


def total_amount(
    by: str = "city",
    start_date: str | None = None,
    end_date: str | None = None,
    city: str | None = None,
    product: str | None = None,
) -> dict[str, float]:
    """按 by（city / product）汇总销售额，支持日期 / 城市 / 产品过滤。"""
    if by not in {"city", "product"}:
        raise ValueError(f"by 只能是 city 或 product，收到：{by}")
    return total_amount_by_key(_subset(start_date, end_date, city, product), by)


def daily_totals(
    start_date: str | None = None,
    end_date: str | None = None,
    city: str | None = None,
    product: str | None = None,
) -> list[dict]:
    """按日期汇总每天销售额（带年份），支持城市 / 产品过滤。"""
    daily = daily_total_amount(_subset(start_date, end_date, city, product))
    return [
        {"date": f"{day:%Y-%m-%d}", "amount": round(float(total), 2)}
        for day, total in daily.items()
    ]


def make_chart(
    by: str = "city",
    start_date: str | None = None,
    end_date: str | None = None,
    city: str | None = None,
    product: str | None = None,
) -> dict:
    """把统计结果画成图存进 charts/，返回图表路径（by=daily 画折线，其余画柱状图）。"""
    sub = _subset(start_date, end_date, city, product)
    if by == "daily":
        points = [
            (f"{day:%Y-%m-%d}", float(total)) for day, total in daily_total_amount(sub).items()
        ]
        out_path = CHARTS_DIR / "assistant_daily.png"
        with _CHART_LOCK:
            line_chart("每日销售额趋势", points, out_path, xlabel="日期", ylabel="销售额")
    elif by in {"city", "product"}:
        totals = total_amount_by_key(sub, by)
        xlabel = "城市" if by == "city" else "产品"
        out_path = CHARTS_DIR / f"assistant_{by}.png"
        with _CHART_LOCK:
            bar_charts([(f"按{xlabel}销售额", totals, xlabel)], out_path)
    else:
        raise ValueError(f"by 只能是 city / product / daily，收到：{by}")
    return {"图表路径": str(out_path.relative_to(ROOT))}


# 工具名 → 函数。模型只会返回一个名字，真正执行靠这张表查
# （≈ Java 里的 Map<String, Supplier<Object>>）
TOOLS = {
    "sales_summary": sales_summary,
    "total_amount": total_amount,
    "daily_totals": daily_totals,
    "make_chart": make_chart,
}

# 三个查询工具共用的过滤参数。抽一处写成 dict，再用 `**` 合并进各自的 properties，
# 避免同一段 JSON Schema 抄四遍（改了一处就全生效）
_FILTER_PARAMS = {
    "start_date": {"type": "string", "description": "起始日期 YYYY-MM-DD，可省略"},
    "end_date": {"type": "string", "description": "结束日期 YYYY-MM-DD，可省略"},
    "city": {"type": "string", "enum": _CITIES, "description": "只看某个城市，可省略"},
    "product": {"type": "string", "enum": _PRODUCTS, "description": "只看某个产品，可省略"},
}

# 给模型看的「工具说明书」：OpenAI 兼容接口的固定格式，模型据此判断何时调、传什么参数。
# parameters 里的 JSON Schema 越明确（类型、enum、description），模型传错参数的概率越低。
TOOL_SPECS = [
    {
        "type": "function",
        "function": {
            "name": "sales_summary",
            "description": "整体概览：订单数、总销售额、平均单笔订单金额最高的城市",
            "parameters": {
                "type": "object",
                "properties": {**_FILTER_PARAMS},
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "total_amount",
            "description": "按维度汇总销售额，返回 {名称: 销售额}，可叠加日期 / 城市 / 产品过滤",
            "parameters": {
                "type": "object",
                "properties": {
                    "by": {
                        "type": "string",
                        "enum": ["city", "product"],
                        "description": "汇总维度：city=按城市，product=按产品",
                    },
                    **_FILTER_PARAMS,
                },
                "required": ["by"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "daily_totals",
            "description": "按日期汇总每天销售额，返回 [{date, amount}]，可叠加城市 / 产品过滤",
            "parameters": {
                "type": "object",
                "properties": {**_FILTER_PARAMS},
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "make_chart",
            "description": "把结果画成图片存到 charts/ 并返回路径；by=daily 画折线趋势图",
            "parameters": {
                "type": "object",
                "properties": {
                    "by": {
                        "type": "string",
                        "enum": ["city", "product", "daily"],
                        "description": "画哪种图：city/product 柱状图，daily 折线图",
                    },
                    **_FILTER_PARAMS,
                },
                "required": ["by"],
            },
        },
    },
]


def run_tool(name: str, arguments: str) -> str:
    """按名字执行工具，把结果转成 JSON 字符串（模型只看得懂文本）。

    执行失败不抛出，而是返回 {"error": ...}：让模型看到错误、下一轮改参数重试。
    这就是「工具调用失败重试」的自愈闭环——重试由模型决策，轮数由 MAX_TOOL_ROUNDS 兜底。
    """
    func = TOOLS.get(name)
    if func is None:
        return json.dumps({"error": f"未知工具：{name}"}, ensure_ascii=False)
    try:
        args = json.loads(arguments or "{}")
        data = func(**args)
    except (json.JSONDecodeError, TypeError, ValueError) as err:
        return json.dumps({"error": f"工具执行失败：{err}"}, ensure_ascii=False)
    return json.dumps(data, ensure_ascii=False)


def _run_calls(calls: list) -> list[str]:
    """并行执行同一轮的全部工具调用，返回顺序与 calls 一致。

    ≈ Java 的 ExecutorService.invokeAll：一次提交多个任务，再按提交顺序收结果。
    模型一次只返回一个 tool_call 时，这个池子里就只有 1 个任务，结果不变。
    """
    with ThreadPoolExecutor(max_workers=len(calls)) as pool:
        return list(
            pool.map(lambda call: run_tool(call.function.name, call.function.arguments), calls)
        )


def ask(messages: list[dict]) -> str:
    """把消息发给模型；模型要调工具就执行并回填，直到它给出最终回答。"""
    for _ in range(MAX_TOOL_ROUNDS):
        message = chat_raw(messages, tools=TOOL_SPECS, tool_choice="auto").choices[0].message

        # 没有 tool_calls：模型认为可以直接回答
        if not message.tool_calls:
            return message.content or ""

        # 有 tool_calls：这一步模型没给答案，而是「申请调用工具」
        # 必须先把这条 assistant 消息原样放回历史，否则下一轮模型对不上账
        messages.append(
            {
                "role": "assistant",
                "content": message.content or "",
                "tool_calls": [
                    {
                        "id": call.id,
                        "type": "function",
                        "function": {
                            "name": call.function.name,
                            "arguments": call.function.arguments,
                        },
                    }
                    for call in message.tool_calls
                ],
            }
        )

        # 并行执行 + 按原顺序回填（role=tool 必须带 tool_call_id 标明回应哪次调用）
        for call in message.tool_calls:
            print(f"[调用工具] {call.function.name} {call.function.arguments}")
        results = _run_calls(message.tool_calls)
        for call, result in zip(message.tool_calls, results, strict=True):
            messages.append({"role": "tool", "tool_call_id": call.id, "content": result})

    return "（工具调用轮数过多，已停止）"


def main() -> None:
    messages = [{"role": "system", "content": SYSTEM_PROMPT}]

    # 命令行带了问题：问一次就走（方便脚本化、也方便测试）
    if len(sys.argv) > 1:
        question = " ".join(sys.argv[1:])
        print(f"你：{question}")
        messages.append({"role": "user", "content": question})
        print(f"模型：{ask(messages)}")
        return

    print("可以问我销售数据（输入 exit 退出）")
    while True:
        question = input("你：")
        if question.strip() in {"exit", "quit"}:
            print("再见！")
            break
        messages.append({"role": "user", "content": question})
        print(f"模型：{ask(messages)}")


if __name__ == "__main__":
    main()
