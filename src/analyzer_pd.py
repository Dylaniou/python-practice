"""数据处理逻辑：读取销售数据并做统计。
用 pandas 重写同样功能做对比。
"""

from pathlib import Path

import pandas as pd


def load_sales(csv_path: Path) -> pd.DataFrame:
    """读取 CSV，返回DataFrame。"""
    return pd.read_csv(csv_path)


def total_amount_by_key(df: pd.DataFrame, by_key: str) -> dict[str, float]:
    """按by_key汇总销售额（amount * quantity）。"""
    total_amount = df["amount"] * df["quantity"]
    return total_amount.groupby(df[by_key]).sum().to_dict()


def daily_total_amount(df: pd.DataFrame) -> pd.Series:
    """按日期汇总每天销售额（amount * quantity），返回按日期升序的 Series。"""
    total_amount = df["amount"] * df["quantity"]
    # 先把 date 列转成真正的日期类型（字符串排序不可靠），再按日期分组求和
    daily = total_amount.groupby(pd.to_datetime(df["date"])).sum()
    return daily.sort_index()


def highest_avg_order_amount_city(df: pd.DataFrame) -> str:
    """返回平均单笔订单金额最高的城市。"""
    total = (df["amount"] * df["quantity"]).groupby(df["city"]).sum()  # 每城市总额
    count = df.groupby("city").size()  # 每城市订单数
    avg = total / count  # 按 index(城市) 对齐相除
    return avg.idxmax()  # 直接返回最大均值的城市名


def filter_sales(
    df: pd.DataFrame,
    start_date: str | None = None,
    end_date: str | None = None,
    city: str | None = None,
    product: str | None = None,
) -> pd.DataFrame:
    """按日期区间 / 城市 / 产品筛选（日期含首尾）；任一条件为 None 表示不筛这一项。

    多个条件是「与」的关系（≈ WHERE a AND b），一个布尔 Series 一路 `&=` 下去。
    """
    dates = pd.to_datetime(df["date"])
    mask = pd.Series(True, index=df.index)  # 先造一个"全都要"的布尔列
    if start_date:
        mask &= dates >= pd.to_datetime(start_date)
    if end_date:
        mask &= dates <= pd.to_datetime(end_date)
    if city:
        mask &= df["city"] == city
    if product:
        mask &= df["product"] == product
    return df[mask]


def date_span(df: pd.DataFrame) -> tuple[str, str]:
    """返回数据的日期范围 (最早, 最晚)，格式 YYYY-MM-DD（带年份，别让调用方去猜）。"""
    dates = pd.to_datetime(df["date"])
    return f"{dates.min():%Y-%m-%d}", f"{dates.max():%Y-%m-%d}"
