"""可视化模块：画柱状图、折线图与组合 dashboard。"""

from pathlib import Path

import matplotlib.pyplot as plt

plt.switch_backend("Agg")  # 无界面后端：只存图片、不开窗口（在线程里画图也不会报 GUI 错误）
plt.rcParams["font.sans-serif"] = ["Microsoft YaHei"]  # 用微软雅黑显示中文
plt.rcParams["axes.unicode_minus"] = False  # 让负号 - 正常显示


def _draw_bar(ax: plt.Axes, title: str, totals: dict[str, float], xlabel: str) -> None:
    """在一张坐标系上画柱状图（不负责存图）。"""
    # 提取城市/产品名称和销售额
    items = sorted(totals.items(), key=lambda kv: kv[1], reverse=True)
    names = [k for k, _ in items]
    values = [v for _, v in items]
    # 画柱状图
    bars = ax.bar(names, values, color="#4C9BE8")
    ax.bar_label(bars, fmt="%.0f")  # 每根柱子顶上显示整数销售额
    ax.set_title(title)
    ax.set_xlabel(xlabel)
    ax.set_ylabel("销售额")
    ax.set_ylim(0, max(values) * 1.15)


def bar_charts(panels: list[tuple[str, dict[str, float], str]], out_path: Path) -> None:
    """画多张柱状图，保存到指定路径。"""
    # squeeze=False：哪怕只画 1 张，axes 也保持"二维数组"形状，
    # 否则 plt.subplots(1, 1) 直接返回单个 Axes，axes[0] 会报错
    fig, axes = plt.subplots(1, len(panels), figsize=(6 * len(panels), 4), squeeze=False)
    for ax, (title, totals, xlabel) in zip(axes[0], panels, strict=True):
        _draw_bar(ax, title, totals, xlabel)
    fig.tight_layout()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_path)
    plt.close(fig)


def _draw_line(
    ax: plt.Axes,
    title: str,
    points: list[tuple[str, float]],
    xlabel: str,
    ylabel: str,
) -> None:
    """在一张坐标系上画折线图（不负责存图）。points 需已按 x 排好序。"""
    # 把「(标签, 值)」拆成两条平行列表，供 ax.plot 使用
    # 写法一（显式推导式，可读性好）：
    # x = [label for label, _ in points]
    # y = [value for _, value in points]
    # 写法二（转置，一行出两列）：
    x, y = zip(*points, strict=True)
    ax.plot(x, y, marker="o", color="#4C9BE8")  # marker="o" 在每个数据点画小圆点
    ax.set_title(title)
    ax.set_xlabel(xlabel)
    ax.set_ylabel(ylabel)
    ax.set_ylim(0, max(y) * 1.15)  # 从 0 起 + 顶部留白，趋势更诚实
    ax.tick_params(axis="x", rotation=45)  # 日期标签倾斜，避免相互重叠


def line_chart(
    title: str,
    points: list[tuple[str, float]],
    out_path: Path,
    xlabel: str,
    ylabel: str,
) -> None:
    """画一张折线图并保存。points 是「(x 轴标签, y 值)」列表，需已按 x 排好序。"""
    fig, ax = plt.subplots(figsize=(8, 4))
    _draw_line(ax, title, points, xlabel, ylabel)
    fig.tight_layout()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_path)
    plt.close(fig)


def dashboard(
    totals_by_city: dict[str, float],
    totals_by_product: dict[str, float],
    points: list[tuple[str, float]],
    summary: list[tuple[str, str]],
    out_path: Path,
) -> None:
    """把两张柱状图 + 一张折线图 + 一块摘要卡拼成 2×2 dashboard 并保存。"""
    fig, axes = plt.subplots(2, 2, figsize=(12, 8))
    _draw_bar(axes[0, 0], "按城市汇总销售额", totals_by_city, "城市")
    _draw_bar(axes[0, 1], "按产品汇总销售额", totals_by_product, "产品")
    _draw_line(axes[1, 0], "每日销售额趋势", points, "日期", "销售额")
    # 右下角放一块纯文本摘要卡：关掉坐标系，只写文字
    card = axes[1, 1]
    card.axis("off")  # 隐藏坐标轴
    card.set_title("摘要")
    card.text(
        0.05,
        0.5,
        "\n".join(f"{label}：{value}" for label, value in summary),
        ha="left",
        va="center",
        fontsize=12,
        linespacing=2,
    )
    fig.tight_layout()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_path)
    plt.close(fig)
