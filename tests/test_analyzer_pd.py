"""计算层测试：自造迷你 CSV，不依赖 data/sales.csv。

对照 JUnit：test_* 函数 ≈ @Test 方法；assert ≈ assertEquals；
@pytest.fixture ≈ @BeforeEach，但它是「按参数名注入」的——测试函数写上 df 就能拿到；
tmp_path 是内置 fixture ≈ @TempDir（每个测试一个独立临时目录，跑完自动清）。
"""

import pytest

from analyzer_pd import (
    daily_total_amount,
    date_span,
    filter_sales,
    highest_avg_order_amount_city,
    load_sales,
    total_amount_by_key,
)


@pytest.fixture
def df(tmp_path):
    """4 行迷你订单：2 城市 × 2 产品 × 3 天，金额都能口算。"""
    csv_path = tmp_path / "mini.csv"
    csv_path.write_text(
        "order_id,date,city,product,amount,quantity\n"
        "1,2026-01-01,上海,手机,100,2\n"  # 200
        "2,2026-01-02,上海,耳机,50,1\n"  # 50
        "3,2026-01-02,北京,手机,100,1\n"  # 100
        "4,2026-01-03,北京,耳机,20,3\n",  # 60
        encoding="utf-8",
    )
    return load_sales(csv_path)


def test_total_amount_by_city(df):
    assert total_amount_by_key(df, "city") == {"上海": 250, "北京": 160}


def test_total_amount_by_product(df):
    assert total_amount_by_key(df, "product") == {"手机": 300, "耳机": 110}


def test_daily_total_amount_grouped_and_sorted(df):
    daily = daily_total_amount(df)
    # 折线必须按时间顺序，所以日期和值都要断言
    assert list(daily.index.strftime("%Y-%m-%d")) == [
        "2026-01-01",
        "2026-01-02",
        "2026-01-03",
    ]
    assert list(daily.values) == [200, 150, 60]


def test_highest_avg_order_amount_city(df):
    # 上海 250/2=125，北京 160/2=80
    assert highest_avg_order_amount_city(df) == "上海"


def test_filter_sales_date_range_includes_both_ends(df):
    sub = filter_sales(df, start_date="2026-01-02", end_date="2026-01-02")
    assert len(sub) == 2  # 同一天有两单，说明首尾两端都含


def test_filter_sales_city_and_product_is_and(df):
    sub = filter_sales(df, city="北京", product="耳机")
    assert len(sub) == 1
    row = sub.iloc[0]
    assert row["amount"] * row["quantity"] == 60


def test_filter_sales_no_match_returns_empty(df):
    assert filter_sales(df, city="深圳").empty


def test_date_span(df):
    assert date_span(df) == ("2026-01-01", "2026-01-03")
