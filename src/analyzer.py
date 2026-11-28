"""数据处理逻辑：读取销售数据并做统计。

本模块只用 Python 标准库（csv / collections），目的是先把流程跑通，
建立对 Python 语法的直觉；后续可用 pandas 重写同样功能做对比。
"""

import csv
from collections import defaultdict
from pathlib import Path


def load_sales(csv_path: Path) -> list[dict]:
    """读取 CSV，返回「每行一个 dict」的列表。

    对比 Java：这里没有 POJO/Bean，dict 就是天然的结构体；
    也没有 Stream，普通 for 循环直接处理。
    """
    with csv_path.open(newline="", encoding="utf-8") as f:
        # DictReader 把首行当表头，之后每行自动变成 dict
        reader = csv.DictReader(f)
        return list(reader)


def total_amount_by_key(rows: list[dict], by_key: str) -> dict[str, float]:
    """按by_key汇总销售额（amount * quantity）。

    对比 Java：defaultdict(float) 类似 HashMap + computeIfAbsent(..., k -> 0.0)，
    但默认值由容器自己兜底，不用写 if 判空。
    """
    totals_by_key: dict[str, float] = defaultdict(float)
    for row in rows:
        key = row[by_key]
        amount = float(row["amount"]) * int(row["quantity"])
        totals_by_key[key] += amount
    return dict(totals_by_key)


def highest_avg_order_amount_city(rows: list[dict]) -> str:
    """返回平均单笔订单金额最高的城市。"""
    total_amount_by_city: dict[str, float] = defaultdict(float)
    total_order_by_city: dict[str, int] = defaultdict(int)
    for row in rows:
        city = row["city"]
        total_amount_by_city[city] += float(row["amount"]) * int(row["quantity"])
        total_order_by_city[city] += 1
    avg_by_city = {
        city: total_amount_by_city[city] / total_order_by_city[city]
        for city in total_amount_by_city
    }
    return max(avg_by_city.items(), key=lambda kv: kv[1])[0]
