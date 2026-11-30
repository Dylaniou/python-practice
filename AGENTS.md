# 项目上下文（供 AI 助手接续使用）

## 一、学习者背景

- 身份：Java 高级开发工程师，正在从零学 Python。
- 学习节奏：偏慢，需要**一步一步来**，每一步都解释清楚「在干嘛、为什么」。
- 讲解偏好：
  - 多用 **Java 类比**（如 `dict` ≈ `Map`、`defaultdict` ≈ `HashMap + computeIfAbsent`、`sorted(key=...)` ≈ `Comparator`、`f-string` ≈ `String.format`）。
  - 主动点出 **Python 与 Java 的思维差异**，提醒不要用 Java 思维写 Python（例如别凡事写类、别硬套接口/依赖注入）。
  - 代码注释用**中文**。
  - 一次不要灌太多内容，先建立直觉，再深入。

## 二、学习目标与路径

- 切入点：**自动化脚本 + 数据处理**（Java 的短板、Python 的强项）。
- 递进路线：脚本 → pandas 数据处理 → 可视化 → 机器学习 → AI/LLM 应用。
- 中期目标：进入 **AI / LLM 应用**方向。

## 三、当前项目

- 项目名：`python-practice`（练手项目，位于本目录）。
- 结构：
  - `data/sales.csv`：10 条示例订单（字段：`order_id, date, city, product, amount, quantity`；`date` 为 A-3 新增，刻意让 3 天各含 2 笔订单，便于按日期汇总）。
  - `src/analyzer.py`：**手写版**。读取 CSV 与通用销售额统计。含 `load_sales(path)`、`total_amount_by_key(rows, by_key)`、`highest_avg_order_amount_city(rows)`（均为计算层，只返回数据、不打印）。
  - `src/analyzer_pd.py`：**pandas 版**（练习 C 新增，与手写版逐项对比）。同名三函数 `load_sales` / `total_amount_by_key` / `highest_avg_order_amount_city`，全部基于 `DataFrame` 向量化实现；另含 `daily_total_amount(df)`（A-3 新增，按日期汇总每天销售额）、`filter_sales(df, start_date, end_date, city, product)`（按日期/城市/产品筛行，布尔 Series 串联 `&=` ≈ WHERE）、`date_span(df)`（返回最早/最晚日期 `YYYY-MM-DD`）。
  - `src/main.py`：入口，负责编排：读数据 → 按城市/产品汇总 → 打印 → 画柱状图 + 折线图 + dashboard → 导出结果 → **AI 点评 → 生成 HTML 报告（本轮新增，一键流水线）**；手写版与 pandas 版都从这里驱动。展示逻辑抽在 `show(title, totals)`，绘图抽在 `bar_charts(...)` / `line_chart(...)` / `dashboard(...)`，导出抽在 `exporter`，点评抽在 `sales_comment.generate_review(df)`，报告抽在 `report.build_report(df)`，`main` 只做组装；AI 那步用 `try/except` 兜住，模型挂了也照样出报告。
  - `src/chart.py`：**可视化层**（练习 D 新增）。拆成 `_draw_bar(ax, title, totals, xlabel)`（在**一张坐标系**上画，不管存图）+ `bar_charts(panels, out_path)`（用 `plt.subplots` 把多张图**并排**在一张画布、统一存图）。柱子按金额降序、配色 `#4C9BE8`、`ax.set_ylim(0, max*1.15)` 留白、柱顶标数值；中文用 `plt.rcParams` 设微软雅黑。另有 `line_chart(title, points, out_path, xlabel, ylabel)`（A-3 新增）：`ax.plot()` 画折线、`marker="o"` 标数据点、x 标签 `rotation=45`；`points` 为 `[(x 标签, y 值), ...]` 纯数据，延续展示层解耦（内部**刻意保留**两种拆列写法作对照笔记：显式推导式 `[label for label, _ in points]` + 实际生效的 `x, y = zip(*points, strict=True)` 转置，**勿当死代码删除**）。折线绘制同样抽成 `_draw_line(ax, title, points, xlabel, ylabel)`，与 `_draw_bar` 对称；另有 `dashboard(totals_by_city, totals_by_product, points, summary, out_path)`（B 新增）：`plt.subplots(2, 2)` 拼 **2×2 画布**（左上城市柱、右上产品柱、左下每日折线、右下**文本摘要卡**：`card.axis("off")` 关坐标轴 + `card.text(...)` 写字），产物 `charts/dashboard.png`。
  - `charts/`：绘图产物目录（`overview.png`：城市 / 产品两子图并排；`daily_trend.png`：每日销售额折线；`dashboard.png`：2×2 组合看板（两柱状 + 折线 + 摘要卡）），由 `main.py` 运行时生成；已在 `.gitignore` 中忽略。
  - `src/exporter.py`：**导出层**（B 新增）。只吃纯数据（`dict` / 列表），与 pandas 解耦，和 `chart.py` 一个思路。含 `export_totals_csv(totals, out_path, name_header)`、`export_points_csv(points, out_path, x_header)`、`export_json(data, out_path)`，共用私有 `_write_csv`（关键：`encoding="utf-8-sig"` 带 BOM 解决 Excel 打开中文乱码、`newline=""` 防 Windows 下多空行）。
  - `output/`：导出的统计结果（`totals_by_city.csv` / `totals_by_product.csv` / `daily_trend.csv` / `summary.json`），由 `main.py` 运行时生成；已在 `.gitignore` 中忽略。
  - `src/llm_hello.py`：**AI/LLM 起步**（新增）。最小示例：用 `openai` SDK（OpenAI 兼容接口）调智谱 `glm-4.7-flash`，问一句话并打印回答（`client.chat.completions.create(model=..., messages=[{"role": "user", "content": ...}])`）。key 从 `.env` 读（`load_dotenv(ROOT / ".env")` + `os.environ["ZHIPU_API_KEY"]`），**绝不硬编码**；`base_url="https://open.bigmodel.cn/api/paas/v4"`（换 base_url 即可切厂商）。
  - `.env`：存放 `ZHIPU_API_KEY`（智谱 API Key）。**已加入 `.gitignore`、不提交**。
  - `src/chat.py`：**多轮对话**（A/B 新增）。终端 REPL：`while True` + `input()` 循环，`messages` 列表逐轮 `append` 用户/模型的每句话，**每轮把完整历史发给模型**（模型无状态，「记忆」靠重发历史）。首条放一条 `{"role": "system", ...}` 设人设/规则（例：「说话简洁明了，不超过两句」）。现为**流式版**：`for piece in chat_stream(messages)` + `print(piece, end="", flush=True)` 边生成边打印，历史里存 `"".join(pieces)` 拼好的完整文本。
  - `src/sales_comment.py`：**AI + 数据**（C 新增）。复用 `analyzer_pd` 算统计 → `build_summary_text(df)` 把「城市/产品/每日销售额」拼成一段中文（**纯数据，不碰 LLM**）→ 作为 prompt 发给模型，输出两句话点评。体现「先备数据、再喂模型」。现为**结构化输出版**：system 里规定只回 JSON、请求带 `response_format={"type": "json_object"}`、`json.loads` 后按「亮点/风险/建议」打印并导出 `output/ai_review.json`。
  - `src/llm.py`：**LLM 客户端封装**（新增）。统一读 key、建客户端（`_client` 建一次复用），把「重试 + 指数退避（1/2/4 秒）」收敛到私有 `_create()`，只对 `RateLimitError` / `APIConnectionError` / `InternalServerError` 重试，最后一次失败才 `raise`。对外三个入口：`chat(messages, **kwargs) -> str`（只取文本）、`chat_raw(...) -> response`（要读 `tool_calls` 时用）、`chat_stream(...) -> Iterator[str]`（流式，逐段产出文本；重试只覆盖建连，中途断流不重试以免重复输出）。`**kwargs` 透传 `response_format`、`tools`、`stream` 等参数。`chat.py` / `sales_comment.py` / `assistant.py` 都走它，不再各写样板。
  - `src/assistant.py`：**命令行问答助手（工具调用）**（新增）。四个**带参工具**：`sales_summary` / `total_amount(by, ...)` / `daily_totals` / `make_chart(by=city|product|daily, ...)`，查询类工具共享 `start_date` / `end_date` / `city` / `product` 四个过滤参数（交叉过滤，多个条件是「与」），schema 里 `city`/`product` 的 `enum` 由数据动态生成（`_CITIES` / `_PRODUCTS`），四个工具共用 `_FILTER_PARAMS` 用 `**` 合并避免抄四遍。筛选下沉到 `analyzer_pd.filter_sales`。`TOOLS` 字典「名字 → 函数」查表执行；`ask()` 循环：模型返回 `tool_calls` → `_run_calls()` 用 `ThreadPoolExecutor` **并行执行** → 以 `role="tool"` + `tool_call_id` 按原顺序回填 → 再问（`MAX_TOOL_ROUNDS=5` 兜底）。`run_tool()` 把参数错误/无数据转成 `{"error": ...}` 回给模型（失败自愈闭环）。**画图必须加锁** `_CHART_LOCK`：matplotlib 的 pyplot 有全局状态，不是线程安全的。
  - `src/report.py`：**HTML 报告**（新增）。读 CSV 统计 + `output/ai_review.json`（没有就显示提示），生成**自包含单文件** `output/sales_report.html`（CSS 内联、不引外部资源，双击即可看/直接分享）。对外只有 `build_report(df)`；实现细节 `_bar_rows(totals, sort=True)`（div 宽度做横向条形，日报表传 `sort=False` 保持时间顺序）与 `_review_html()` 已按下划线约定标为内部。
  - `output/` 新增产物：`ai_review.json`（AI 结构化点评）、`sales_report.html`（可分享报告）。
  - `requirements.txt`：已声明 `pandas`、`numpy`、`matplotlib`、`openai`、`python-dotenv`（运行依赖）+ `ruff`、`pytest`（开发工具，单独标注）；`requests` 注释保留，待后续按需启用。
  - `tests/`：**自动化测试**（2026-11-28 新增，pytest 9.2.0）。`conftest.py` 把 `src/` 插进 `sys.path`（脚本式布局没做成 package）；`test_analyzer_pd.py` 8 个用例（城市/产品汇总、按日排序汇总、最高均值城市、日期区间含首尾、城市+产品 AND、空结果、date_span），`test_exporter.py` 5 个用例（CSV 有 BOM 且无 `\r\r\n`、降序与格式化、points 表头、JSON 无 BOM 且中文不转义、自动建父目录）。原则：**测试数据用 `tmp_path` 自造，不读 `data/sales.csv`**（否则改示例数据测试就红）。运行：`.\.venv\Scripts\python.exe -m pytest -q`（当前 13 passed）。暂未覆盖：`assistant.py`/`sales_comment.py`（需 mock LLM）、`chart.py`（需断言图片）。
  - `ruff.toml`：ruff 配置（lint + format 一体）。`line-length = 100`、`target-version = "py312"`、启用规则 `E/F/I/UP/B`。
  - `.venv/`：虚拟环境（由 Python 3.12.10 创建，已装 pandas、matplotlib、ruff）。

## 四、已完成进度

1. 搭好项目骨架 + 虚拟环境，跑通 `main.py`。
2. 已讲解并学习过的知识点：
   - `dict.items()` 视图对象
   - `sorted(iterable, key=..., reverse=True)`
   - `lambda` 匿名函数：`key=lambda kv: kv[1]`
   - 元组解包：`for city, total in ...`（同一语法也用于 `fig, ax = plt.subplots()` 接收**多返回值**、`for label, _ in points` 拆元组；`_` 是「拿到了但不用」的**约定名**，非特殊语法）
   - `f-string` 格式规范：`{total:>10,.0f}`（右对齐 / 宽度 / 千分位 / 保留 0 位小数）
   - 虚拟环境激活与 IDE 解释器选择
   - `if __name__ == "__main__":` 入口机制（`.py` 文件是「模块」而非「类」；只有被直接运行的那个模块 `__name__` 才是 `"__main__"`，被 import 时等于模块名）
   - 分层职责：计算函数只 `return` 数据，打印放到最外层（对比 Java：Service 里别直接 `System.out.println`）
   - `defaultdict` 是 `dict` 的子类；对外返回时用 `dict(...)` 包一层，避免「访问不存在的 key 会静默造键」的默认值行为泄漏
   - `defaultdict` 的「**缺键兜底**」= 读一个不存在的键时不报 `KeyError`，而是**自动建键并填入默认值**（`defaultdict(float)` 填 `0.0`）。等价于**隐式 `computeIfAbsent`**，关键差异是**「读」这个动作带写副作用**（Java 的 `get` / `getOrDefault` 都是纯读，不改 map）
   - 判断某个 dict 该不该用 `defaultdict` 的口诀：**看那一行是 `+=` 还是 `=`**。`+=` 要先读旧值→需要兜底；`=` 直接赋值→普通 `{}` 就够。滥用会把「key 拼错」从 `KeyError` 变成**静默污染数据**
   - Python 类型注解**只服务人与静态检查器，不参与运行时**（对比 Java 泛型：注解里写一次即可，构造调用不再写类型参数）
   - PEP 8：顶层 `def` 之间 2 个空行、逗号后加空格
   - **下划线命名约定（Python 没有 `private`）**：`_name` 单下划线前缀 = 「内部实现，别从外面碰」，**纯约定、运行时不管**，唯一的机器语义是 `from m import *` 会跳过它；`__name` 是类内的名称改写（name mangling，变成 `_类名__name`），**不等于私有**；`__init__` 这类前后双下划线是协议方法；`class_` 后缀下划线用来避开关键字。判断标准：**「这是给别人用的接口，还是我的实现细节？」**——细节随时可能改，就加 `_`（`_create` / `_draw_bar` / `_subset` / `_client` / `_CHART_LOCK`）；一旦公开就要对调用方负责（`chat` / `bar_charts` / `build_report` / 四个工具名）。副作用：IDE 默认不补全 `_` 开头的成员。Java 对比：`private` 是编译器强制，Python 是君子协定。
   - `max(dict)` / `sorted(dict)` 遍历的是**键**（不是键值对），必须 `.items()`
   - `max(...)` 返回**元素本身**（传 items 时是元组，要 `[0]`），而 `sorted(...)` 返回列表可直接解包——这是 `max` 更容易写错的原因
   - dict 推导式 `{k: v for k in ...}`（≈ Java `stream().collect(toMap(...))`）。**表达顺序与 Java 相反**：Python 先写「要生成什么」（`key: value`），再写「数据从哪来、遍历谁」（`for ...`）；Java Stream 则是先数据源、最后 `collect` 收尾。读的时候反向看（先 `for` 后前面）
   - 推导式的三种形态：`[expr for x in ...]` 列表 / `{expr for x in ...}` **集合**（`{}` 里没冒号）/ `{k: v for x in ...}` 字典；可在末尾挂 `if` 做筛选（≈ `stream().filter()`）。建议最多一层 `for` + 一个 `if`，再复杂就退回普通循环
   - **「(x, y) 点对列表」拆成两列**的两种写法：① 显式 `x = [label for label, _ in points]` / `y = [value for _, value in points]`（≈ `stream().map(...).toList()`，可读性好）；② 转置 `x, y = zip(*points)`（`zip(*points)` 把「列表套元组」**转置**成两行，一行出两列，很 Pythonic；代价是 x/y 是**元组**、且 `points` 为空时 `zip()` 掏不出两个值会 `ValueError`）。注意：推导式的循环变量作用域是**局部**的（Python 3 起），执行完不残留到外层；普通 `for` 循环变量则**会**泄漏到外层——与 Java `for` 变量「出循环即失效」不同。`ax.plot(x, y, marker="o", color=...)` 里的 `marker=` / `color=` 是**关键字参数**（Java 无等价物，须靠重载/Builder）
   - Python `/` 是**真除法**（结果总是 float，哪怕两边都是 int），`//` 才是整除；对比 Java `int/int` 截断
   - **虚拟环境绑定解释器版本**：`.venv` 里是从该版本复制来的实体 `python.exe`，`pyvenv.cfg` 只是路径记录、不是开关 → 换 Python 版本必须**删掉重建**，手改 `home` 会造出「3.15 的 exe 加载 3.12 标准库」的坏环境（类比：改 jar 清单去指向另一个 JDK）
   - 装包走国内镜像 `-i https://pypi.tuna.tsinghua.edu.cn/simple`（≈ Maven 换阿里云私服）；`pip install -r requirements.txt` 让依赖文件成为唯一来源
3. **练习 A 已完成**：将 `total_amount_by_city` 泛化为 `total_amount_by_key(rows, by_key)`，一份代码支持按城市/产品两个维度汇总；输出已验证正确（城市 4 组、产品 3 组）。
4. **练习 B 已完成**：`highest_avg_order_amount_city(rows)` 返回「平均单笔订单金额最高的城市」（总额 ÷ 订单数），输出验证为上海。过程中踩了 `max(dict)` 未用 `.items()` 的坑；最终把平均值那一步用 **dict 推导式**收尾（`avg_by_city` 直接由推导式生成，不再需要 `defaultdict` 的兜底）。
5. **环境准备完成（进入 pandas 的前提）**：因 3.15 过新、第三方库缺预编译包，改装 **Python 3.12.10**；`.venv` 已删除并原路径重建（换版本必须重建，不能只改 `pyvenv.cfg`）；`pandas 3.1.1` + `numpy 2.5.5` 已装好并验证可 import。
6. **练习 C 已完成：用 pandas 重写三个统计**。新建 `src/analyzer_pd.py`，三函数全部跑通，输出与手写版**逐项一致**（城市/产品汇总、平均单笔最高的城市=上海）。`analyzer.py` 保留做对比。过程中掌握的 pandas 概念：
   - `DataFrame` ≈ **内存里的表**（≈ 一张 result set）；`Series` ≈ 一列（带 index 的一维数组）。左边 `0/1/2...` 是**索引**，不是数据字段。
   - `df["amount"] * df["quantity"]` 是**整列向量化**运算（底层 C 循环），对比 Java 逐行 `for`。
   - `groupby(...).sum()` ≈ SQL `GROUP BY` + 聚合；`groupby("city").size()` ≈ `COUNT(*)`。
   - **`groupby` 的分类依据必须显式给**：对「抠出来的独立 Series」写 `Series.groupby("city")` 会报 `KeyError`（它在 Series 自己的 index 里找标签 `city`）；正确是 `Series.groupby(df["city"])`（传那一列 Series），或留在 DataFrame 上 `df.groupby("city")[...]`。
   - **两个 Series 直接 `/` 会按 index 自动对齐**（城市名对齐），不用手动匹配行。
   - `Series.idxmax()` 返回**最大值的 index**（此处即城市名）——用来替代「`.to_dict()` + 手写 `max(.items(), key=)[0]`」。
   - **`.to_dict()` 是「退出 pandas 世界」的分界线**：一旦转换，`idxmax` 等向量化能力全部失效，只能退回手写聚合。
   - **运算符优先级**：Python 里 `.`（方法/属性）**高于** `*`。长链 `a * b.groupby().mean().to_dict()` 会先把右边算成 **dict**，再 `Series * dict` → `TypeError`。长链务必盯住「每一步得到的是 Series 还是 dict/标量」。
7. **引入 ruff 完成**（工具化，替代手工抠 PEP 8）。版本 `0.17.6`（IDE 已自动装好，`pip` 报 `Requirement already satisfied`）。新增 `ruff.toml` 配置。
   - 三个命令：`ruff check .`（只查不改）/ `ruff check . --fix`（能修的自动修）/ `ruff format .`（自动排版）。
   - 首次 `check` 报 3 处：2 个 `I001`（import 未分组/排序——**标准库与第三方之间要空一行**，组内按字母排序，带别名的长 import 会拆多行）+ 1 个 `E501`（某行 165 > 100）。`--fix` 修掉 2 个 `I001` 后 `E501` 随之消失；`format` 又规范了 docstring（三行收一行）与行内注释空格。最终 `All checks passed!`，程序输出不变。
   - 概念：`ruff check` ≈ Checkstyle / SpotBugs；`ruff format` ≈ google-java-format / Spotless；`I001` ≈ IDE 的 Optimize Imports。配置只选 `E/F/I/UP/B`，**未选 `W`**（行尾空格等）故这类不报。
   - 用法约定：以后**写完代码先 `ruff format .` + `ruff check .`**，不再手工抠风格。
8. **练习 D 已完成：matplotlib 可视化**。新建 `src/chart.py`，`bar_chart(title, totals, out_path, xlabel)` 把 `totals` 画成柱状图存到 `charts/`（`city_sales.png` / `product_sales.png`），已从 `main.py` 驱动、跑通。改动：柱子按金额**降序**、柱顶用 `plt.bar_label(bars, fmt="%.0f")` 标数值、x 轴标签由调用方传入（不再写死）。过程中掌握的 matplotlib 概念：
   - `Figure` ≈ 整块**画布**；`Axes` ≈ 画布上的**坐标系**（真正画图处）；`plt.*` 是「当前画布」的快捷入口。
   - `plt.bar(x, y)` ≈ ECharts 的柱状图；`plt.savefig(path)` 存图、`plt.close()` 释放（别在内存堆图）。
   - **中文乱码坑（必踩）**：matplotlib 默认字体不含中文 → 标题/城市名显示成**方框**。Windows 上须设 `plt.rcParams["font.sans-serif"] = ["Microsoft YaHei"]` + `plt.rcParams["axes.unicode_minus"] = False`。
   - **分层**：绘图是**展示层**，`bar_chart` 只吃 `dict`，与手写版/pandas 版计算层解耦——两个版本的 `totals` 都能喂。
   - **路径**：绘图产物放项目根 `charts/`，**不要混进放源数据的 `data/`**；统一用 `ROOT = Path(__file__).resolve().parent.parent` 拼路径。
   - `plt.bar_label` 是 3.4+ 新 API，比手写 `plt.text` 标注省事。
9. **练习 D 打磨 A-1 / A-2 完成**（可视化进阶，函数已重构为 `_draw_bar` + `bar_charts`）：
   - **A-1 配色 + y 轴留白**：`color="#4C9BE8"`（十六进制 `#RRGGBB` ≈ Java `Color.decode("#4C9BE8")`；`#FFFFFF` 是纯白＝柱子隐身）；`ax.set_ylim(0, max(values) * 1.15)` 既保证**柱子从 0 基线起**（柱状图靠柱高表意，基线不为 0 会骗人），又给柱顶数字留空间。
   - **A-2 多图并排（显式 Figure/Axes API）**：`fig, axes = plt.subplots(1, N, figsize=(6*N, 4))` 返回 `figure` + **子图数组**（`axes[0]`/`axes[1]`）；把 `plt.xxx(v)` 换成 `ax.set_xxx(v)`（`plt.bar`→`ax.bar`、`plt.savefig`→`fig.savefig`）；`fig.tight_layout()` 自动调子图间距；`plt.close(fig)` 显式关这块画布。
   - **拆函数分层**：`_draw_bar(ax, ...)`（只管画一张、不管存图）+ `bar_charts(panels, out_path)`（拼画布 + 存图）。`panels` 类型 `list[tuple[str, dict[str, float], str]]`，即「(标题, totals, x 轴标签) 的列表」。
   - **惰性求值**：`zip(...)` 返回**惰性迭代器**，不遍历它就什么都不做（≈ Java Stream 没有终止操作不执行）。`zip(axes, panels)` 独立成句＝**死代码**，还触发 ruff `B905`（要求显式 `strict=`）。配对写法：`for ax, (title, totals, xlabel) in zip(axes, panels, strict=True):`。
   - **尾随逗号**：多行集合 / 参数列表末尾那个逗号是**推荐风格**（增删元素时 diff 只动一行），`ruff format` 会强制保留（magic trailing comma）。Java 对比：数组初始化 `{1, 2, 3,}` 允许，方法参数不允许；Python 两者都允许。
   - `plt.Axes` 可用作 `ax` 的类型注解（已实测存在）。
10. **练习 D 打磨 A-3 完成**（折线图 · 时间趋势）：
   - **数据准备**：给 `data/sales.csv` 加 `date` 列；刻意让 3 天各含 2 笔订单，`groupby` 才有汇总意义（一天一单 = 没聚合）。
   - **计算层**：`analyzer_pd.py` 新增 `daily_total_amount(df)` = `(df["amount"] * df["quantity"]).groupby(pd.to_datetime(df["date"])).sum().sort_index()`。要点：**先 `pd.to_datetime` 再分组**（字符串排序对日期不可靠）；`.sort_index()` 保证折线是时间顺序（≈ SQL `GROUP BY date ORDER BY date`）。
   - **展示层**：`chart.py` 新增 `line_chart(title, points, out_path, xlabel, ylabel)`，`ax.plot(x, y, marker="o", color=...)`；沿用「只吃纯数据」——`points` 是 `[(日期, 销售额), ...]`，由 `main` 从 Series 转换后喂入，与 pandas 解耦。
   - **细节**：`ax.tick_params(axis="x", rotation=45)` 让日期标签倾斜防重叠；`ax.set_ylim(0, max*1.15)` 从 0 起（柱状图**必须**、折线图可选，从 0 起趋势更诚实）。产物 `charts/daily_trend.png`，`ruff check` 全绿、统计输出不变。
11. **练习 D 打磨 B 完成**（多图 dashboard + `output/` 导出）：
   - **dashboard**：`plt.subplots(2, 2)` 拼 **2×2 画布**（左上城市柱、右上产品柱、左下每日折线、右下**文本摘要卡**）。抽象上把折线也抽成 `_draw_line(ax, ...)`，与 `_draw_bar` **对称**——`line_chart` / `dashboard` 共用同一份绘制逻辑。`plt.subplots(2, 2)` 返回的 `axes` 是**二维数组**，用 `axes[行, 列]` 取子图（≈ Java `int[2][2]`）。
   - **文本摘要卡**：`card.axis("off")` 关坐标轴 + `card.text(x, y, s, ha=/va=)` 写字；坐标是 **0~1 的相对比例**、不是数据坐标；`"\n".join(...)` 拼多行、`linespacing=2` 拉开行距。
   - **导出层** `src/exporter.py`：只吃纯数据（`dict` / 列表），与 pandas 解耦。`csv.writer(...).writerows(rows)` 写 CSV；**两个必踩坑**——`encoding="utf-8-sig"`（带 BOM，否则 Excel 打开中文乱码）、`newline=""`（Windows 上不写会每行多一个空行）。`json.dumps(data, ensure_ascii=False, indent=2)` 写 JSON，`ensure_ascii=False` 才不让中文变 `\uXXXX`（≈ Jackson `writeValueAsString`）。
   - **CSV vs JSON 选型**：CSV 是一张**扁平二维表**，适合 Excel；JSON 能表达**嵌套结构**，适合程序/前端读——正好为「动态简历」远期项目铺路。
   - 产物：`charts/dashboard.png` + `output/`（`totals_by_city.csv` / `totals_by_product.csv` / `daily_trend.csv` / `summary.json`）；`ruff format` / `check` 全绿，统计输出不变。
12. **AI / LLM 起步：第一次跑通大模型 API（智谱 GLM-4.7-Flash）✅**。新增 `src/llm_hello.py`，从「申请 key → 存 `.env` → 写脚本 → 跑通」完整走了一遍，终端成功打印模型回复。要点：
    - **国产大模型全走「OpenAI 兼容」接口**：只需 `api_key` / `base_url` / `model` 三个参数即可换厂商（≈ JDBC 换驱动，SQL 不变）。
    - **首站选智谱 `glm-4.7-flash`**：输入输出**永久免费**，适合零成本起步。选型口径：起步先用免费额度跑通；要代码能力/性价比用 **DeepSeek**；要省钱跑量用 **豆包 Lite**（都 OpenAI 兼容）。
    - **key 不硬编码**：存项目根 `.env`（已加 `.gitignore`），代码用 `python-dotenv` 的 `load_dotenv(ROOT / ".env")` + `os.environ["ZHIPU_API_KEY"]` 读（≈ 读 `application.yml` / `System.getenv`）。顺带澄清：VS Code 的 `python.terminal.useEnvFile` 提示与本方案**无关**（那条是「把 .env 注入终端环境变量」，我们走的是「代码主动读 .env」，故保持关闭）。
    - **调用三件套**：`OpenAI(api_key=, base_url=)` 建客户端 → `client.chat.completions.create(model=, messages=[...])` 发请求 → `response.choices[0].message.content` 取回答。SDK 把「拼 HTTP → 发 → 解析 JSON」全包了（≈ `RestTemplate` + Jackson）。
    - **`messages` 是「列表套字典」**：每条 `{"role": ..., "content": ...}`，角色有 `user` / `assistant` / `system`；**多轮对话 = 把历史消息按顺序塞进这个列表**（≈ 维护一个 `List<Message>`）。
    - **新增依赖**：`openai 3.59.0`、`python-dotenv 1.2.4`（已写入 `requirements.txt`）。`ruff format` / `check` 全绿。
13. **AI / LLM 应用：多轮对话 + system 人设 + 接数据点评（A/B/C）✅**。
    - **A 多轮对话**（`src/chat.py`）：`messages = []` 逐轮 `append`；`while True` + `input()` + `break` 做 REPL；`in {"exit","quit"}` 是集合成员判断（≈ `Set.of(...).contains`）。**关键认知：LLM 无状态**，「记得上文」全靠每轮重发完整历史。验证：问「我叫什么名字」能答出上文说的「小明」。
    - **B system 人设**：`messages` 首条放 `{"role": "system", "content": ...}` 设规则；实测把长问题回答压到两句。
    - **C 接数据**（`src/sales_comment.py`）：`build_summary_text(df)` 只做「pandas 统计 → 拼中文文本」（不碰 LLM），再整段作为 prompt 交给模型点评——「数据 → 组织 → 生成」的最小闭环，为「动态简历」铺路。语法：`"、".join(...)`（≈ `String.join`）、f-string 对日期对象格式化 `f"{day:%m-%d}"`（≈ `SimpleDateFormat`）。
    - **踩坑**：`429 RateLimitError`（免费模型过载）——**服务端限流**，重试即可；真实应用需「重试 + 退避」（暂缓）。
    - **ruff**：`sales_comment.py` 触发 `I001` —— 本地模块 `analyzer_pd` 属**第一方**，要与第三方（`dotenv`/`openai`）**空行分组**（顺序 std → third-party → first-party）。`--fix` 修好，`All checks passed!`。

## 五、下一步（教学待办）

- **演进路线前三站已完成**：脚本 → pandas → 可视化；ruff 工具化也已就绪，`ruff check` 全绿。
- **可视化打磨进度**：A-1 配色 + y 轴留白 ✅ / A-2 多图并排（`plt.subplots`）✅ / **A-3 折线图画「时间趋势」✅**（已给 `data/sales.csv` 加 `date` 列 → `daily_total_amount` 按日期汇总 → `line_chart` 用 `ax.plot()` 画折线，产物 `charts/daily_trend.png`）。
- **可视化再推进一步 ✅（B）**：多图 dashboard（`dashboard()` 拼 2×2 画布）+ `output/` 导出（`exporter.py` 导 CSV/JSON）。可视化到此**告一段落**。
- **下一站已开动：AI / LLM 应用 🚧**（调大模型 API、写 prompt、做小应用，偏工程；也是「动态简历」远期项目的前置能力）。原候选「机器学习」暂缓 / 后置。
  - ✅ **里程碑 1：跑通大模型 API**（智谱 `glm-4.7-flash`，`src/llm_hello.py`，key 走 `.env`）。
  - ✅ **里程碑 2：多轮对话 + system 人设 + 接数据点评**（`src/chat.py` / `src/sales_comment.py`，即 A/B/C 三步）。
  - ✅ **里程碑 3：工程化 + 小应用**（1-2-3-4 全部落地）：
    - ① 重试 + 退避 → `src/llm.py` 的 `_create()`（指数退避 1/2/4 秒，只重试 429/网络/5xx）。
    - ② 结构化输出 → `sales_comment.py` 用 `response_format={"type": "json_object"}` + system 规定格式，`json.loads` 后按字段消费。
    - ③ 点评落盘 → `output/ai_review.json`（`export_json`）。
    - ④ 小应用 → `src/assistant.py`（工具调用问答助手）+ `src/report.py`（自包含 HTML 报告）。
  - ✅ **里程碑 4：流水线 + 带参工具 + 并行调用**（本轮 1-2-3 落地）：
    - ① **一键出报告**：`main.py` 末尾接上 `sales_comment.generate_review(df)`（点评）→ `report.build_report(df)`（HTML）。两个脚本都从 `main()` 里拆出可复用函数，「脚本能单独跑」和「被别人 import 调用」两不误；AI 那步 `try/except` 兜底，模型挂了照样出报告。
    - ② **带参工具**：工具从「无参四个」重构成「三个带参」——`total_amount(by, start_date, end_date)` / `sales_summary(...)` / `daily_totals(...)`；参数语义写在 `TOOL_SPECS` 的 JSON Schema 里（`by` 用 `enum` 限定、日期写 `YYYY-MM-DD`），日期过滤下沉到计算层 `filter_by_date`。实测模型能自己从「1月3日到5日按城市」里抽出 `{"by":"city","start_date":"2026-01-03","end_date":"2026-01-05"}`。
    - ③ **并行 + 失败自愈**：`_run_calls()` 用 `ThreadPoolExecutor` 并行跑同一轮的多个 `tool_calls`（结果按原顺序回填）；`run_tool()` 把参数错误 / 空结果转成 `{"error": ...}` 交给模型，模型自己改参数重试，`MAX_TOOL_ROUNDS` 兜底。实测问「2月1日之后有订单吗」，模型一轮并发调 3 个工具，拿到错误后正常告知无数据。
  - ✅ **里程碑 5：流式输出 + 工具交叉过滤/画图**：
    - ① **流式**：`llm.chat_stream()` 用 `stream=True` 逐段 `yield`（跳过 `choices` 为空、`content` 为 `None` 的 chunk）；`chat.py` 用 `print(..., end="", flush=True)` 边生成边打印。关键认知——**流式只是展示方式，历史里仍要存拼好的完整字符串**；且流式重试只能覆盖建连，中途断流重来会重复输出。工具调用场景暂不流式（要拼 `tool_calls` 增量，复杂且收益低）。
    - ② **交叉过滤**：`filter_by_date` 升级为 `filter_sales(df, 日期, 城市, 产品)`，条件用 `&= ` 串成 AND；工具加 `city`/`product` 参数，`enum` 从数据动态生成。
    - ③ **画图工具** `make_chart`：直接复用 `chart.py`，产物落 `charts/assistant_*.png`，返回相对路径给模型转述。
    - 🐞 过程中修掉两个真问题：(a) `bar_charts` 只传 1 张图时会崩（`plt.subplots(1,1)` 返回单个 Axes 而非数组）→ 加 `squeeze=False`；(b) 在线程池里画图触发 matplotlib GUI 报错（`main thread is not in main loop`，甚至 `Tcl_AsyncDelete` 崩溃）→ `plt.switch_backend("Agg")` + `_CHART_LOCK` 串行画图。**教训：并行前先确认第三方库是否线程安全。**
  - 🗑️ **里程碑 6：Trae 部署（已废弃）**（2026-11-29 站点被手动删除）。当时用 deployment 插件（`trae-deploy` CLI，StaticWeb 类型）部署成公开站点，原地址 `https://37mhegqg204x9jjxeqt.traesite.cn` 已失效，**不要再引用**。该方式已不再使用，后续统一走 Cloudflare Pages。
  - ✅ **里程碑 7：Cloudflare Pages 自动部署上线**（2026-11-29）。公网地址 **https://python-practice-eex.pages.dev**（`-eex` 后缀是平台自动补的，因为 `python-practice` 名字被占）。
    - 配置：连 GitHub 仓库 `Dylaniou/python-practice`（私有仓库可用）、Production branch `main`、Framework preset `None`、Build command **留空**、Build output directory **`docs`**。因为是纯静态、无需构建，Pages 直接把仓库里的 `docs/` 当产物发布。
    - **关键前提**：Pages 只发布 Git 仓库内的文件，而 `output/` 被忽略 → `report.py` 现在**同时写两份**：`output/sales_report.html`（本地看）+ `docs/index.html`（入库，供 Pages 发布）。`docs/` **必须提交进仓库**，不要加进 `.gitignore`。
    - **更新线上报告的流程**：`python src/main.py`（或只跑 `python src/report.py`）→ `git add docs/index.html` → `git commit -m "..."` → `git push` → Cloudflare **自动重新构建部署**（约 1 分钟），无需任何本地部署命令。
    - 注意：站点是**公开可访问**的（任何人拿到链接都能看），但仓库保持私有；`.env` 与 API key 未入库，不受影响。
  - ⏸️ **「动态简历」原型目前暂停**（学习者 2026-11-28 选择「暂停」，未提供知识库输入，未开始写代码）。
  - ⏭️ **恢复时的入口**：先确知识库用哪份材料（现有 `AGENTS.md` + `src/` 做 MVP，或指定笔记目录），再写「读取 → 结构化 → 渲染」的最小链路。其余候选：① 把助手做成 Web 界面（Flask/FastAPI + SSE）② 给工具加向量检索（接知识库）③ 报告自动重部署（脚本化）。
  - 🐞 **「模型瞎编年份」排查记**：模型答「最近数据是 2023 年 1 月 1~7 日」，真实数据是 2026 年。根因不在模型——`daily_totals` 用 `f"{day:%m-%d}"` 返回日期，**年份丢了**；`sales_summary` 又没给日期范围。模型无从得知年份，就用自己的先验填了个 2023。修法：① 工具日期一律 `%Y-%m-%d` 全量给；② `sales_summary` 增加「数据日期范围」（新增 `analyzer_pd.date_span`）；③ system 里补一句「工具没给的信息不要猜，需要就再调工具」；④ `sales_comment.build_summary_text` 的 prompt 同样补全日期。**教训：排查幻觉先看「喂进去的上下文缺了啥」，别急着改 prompt。**
  - 🔍 **全仓日期审计（后续复查）**：所有 `%m-%d` 已清零。现在约定——**凡会流出 Python 的日期（工具返回值 / prompt / CSV / JSON / HTML）一律 `%Y-%m-%d`**；只有纯图表的 x 轴标签可省年份但本项目也统一用全日期。审计中还发现旧产物 `output/daily_trend.csv`、`summary.json` 是修复前生成的（短日期），已重跑流水线刷新。`assistant.total_amount` 返回值不含日期属**正常**：它没有「日期区间」字段，但调用参数本身就表达了区间，且不返回任何日期字符串，不会被误读年份。 随后**全项目扫了一遍 `%m-%d`**，又补修两处：`main.points`（喂给折线图 / `daily_trend.csv` / `summary.json` 的日期，丢年份＝丢数据）与 `report.py` 日报表标签，统一改 `%Y-%m-%d`；`analyzer_pd` 内部用 `Timestamp` 本来就完整，`total_amount` 不返回日期但区间是模型自己传的，无风险。
### 剩余四站路线（2026-11-30 整理，按依赖排序）

> 原则：一次只推一站，每站收尾都跑 `ruff format .` + `ruff check .` + `pytest -q`；凡会流出 Python 的日期一律 `%Y-%m-%d`；新的可公开产物照旧走 `docs/` → Cloudflare Pages 自动发布。

**B · RAG 检索增强（下一站，最高优先级）**

理由：`assistant.py` 的 `tool_calls` 循环已是「最简 ReAct」，缺的是「模型不知道的私有知识从哪来」。计划 7 步：

| 步骤 | 做什么 | 关键概念（Java 类比） |
| --- | --- | --- |
| B0 | 概念预热，一次只讲一个 | Token（≈ 分词后的 `List<String>`）/ 上下文窗口（≈ 缓冲区上限）/ Embedding（≈ `List<float>` 语义指纹）/ 余弦相似度（≈ 向量夹角，越近越像） |
| B1 | 语料准备 | 直接读 `AGENTS.md` + `src/*.py`，不需要 PDF 解析器 |
| B2 | 分块 chunk | 按标题 / 函数切，每块带元数据（来源文件、行号） |
| B3 | 向量化 | 智谱 `embedding-3`，复用现有 key；向量先存本地 JSON，不引向量库 |
| B4 | 检索 | numpy 算余弦相似度 + top-k（≈ `stream().sorted().limit(k)`） |
| B5 | 拼 prompt 回答 | 「检索片段 + 问题」喂模型，配 20 条小问题集验证 |
| B6 | 接进助手（可选） | `search_docs` 成为第 5 个工具 |

产物：`src/rag.py`，能答「`llm.py` 的重试策略是什么」这类项目内问题。

**E · 工程化**（排在 B 之后——有了检索才有真实的「上下文超限」场景）

1. 上下文预算：token 计数 + 超长截断 / 摘要
2. 降级链：主模型 → 备用模型 → 兜底文案
3. 成本日志：`output/llm_log.jsonl`（模型、tokens、耗时）
4. 迷你评测：`src/evals.py`，固定用例 + 断言

**A · Web 界面**（把 `assistant.py` 搬上浏览器）

1. FastAPI 包一层 `/chat`（先非流式跑通）
2. SSE 流式（复用 `chat_stream`）
3. 前端一页纸（输入框 + 流式输出）
4. 部署注意：**Cloudflare Pages 只能托管静态文件**，后端需另选（本地 / Workers / 其他免费平台），到这一步再定

**D · 动态简历**（远期，需先确定知识库材料）

读取 → 结构化 JSON（基本信息 / 技能 / 项目 / 经历）→ 渲染动态页 →（可选）接 RAG 做「简历问答」。

### 工具配置（2026-11-30）

- `.prettierignore`：忽略 `AGENTS.md`，防止 Prettier 把 `_` `*` `~` 转义、压平嵌套列表。
- `.vscode/settings.json`：`[markdown]` 关闭 `editor.formatOnSave`（项目级，本项目所有 `.md` 都不再存盘自动排版）。

- **📌 待办 · 个人项目（远期目标）**：做一个「**自动读取个人知识库 + 动态可交互的个人简历**」展示项目。
  - 目标：程序自动读取本人的知识库（如笔记 / 文档 / 结构化数据），生成一份**动态、可交互**的个人简历页面（而非写死的静态页）。
  - 关键词：知识库读取 → 数据结构化 → 动态渲染 / 交互展示；提前到了 **AI / LLM 应用**方向的能力（读取 + 组织 + 生成）。
  - 状态：**尚未开始**，等当前学习路线（机器学习 / AI·LLM）推进到合适阶段再落地。
- 约定：新代码同样先 `ruff format .` + `ruff check .` 收尾；改了计算层/导出层逻辑后再跑 `pytest -q`。

## 六、环境信息

- 操作系统：Windows
- **版本管理**：2026-11-28 安装 Git 2.56.1（`C:\Program Files\Git\bin\git.exe`，安装包走 npmmirror 镜像；**旧终端 PATH 不刷新，需新开终端才能直接敲 `git`**，否则用完整路径调用）。已 `git init -b main`。提交身份**只写在仓库本地配置**（`user.name=Dylan`、`user.email=dylan@noreply.github.com`），未动全局配置。`.gitignore` 已覆盖 `.env` / `.venv/` / `charts/` / `output/` / `__pycache__/` / `.ruff_cache/` / `.pytest_cache/`。注意：**`output/` 与 `charts/` 被忽略，不进版本库；报告的公网发布改为 Cloudflare Pages（https://python-practice-eex.pages.dev），靠仓库内的 `docs/index.html` 发布，`docs/` 必须提交**（详见「里程碑 7」）。
- **远程仓库**：GitHub `https://github.com/Dylaniou/python-practice`（私有，本地 `origin`，`main` 已建立跟踪）。首次 push 走 Git Credential Manager 浏览器授权（第一次因授权窗口被取消而失败，重试授权后成功），之后凭据已缓存，直接 `git push` 即可。已验证远程文件列表不含 `.env`。日常流程：`git status -s` → `git add <文件>` → `git commit -m "..."` → `git push`。
- **项目解释器：Python 3.12.10**（原先用 3.15.2；因 3.15 太新、部分第三方库无预编译包，改用 3.12）
  - 机器上 3.15.2 仍保留，`py -0` 可看到两个版本；`py -3.12` 可显式指定
- 重要：`python` / `python3` **不在 PATH 里**，直接敲会报「无法识别」；必须用 `py` 启动器，或先激活项目虚拟环境再用 `python`。
- 虚拟环境路径：`.\.venv\Scripts\python.exe`（已由 3.12 重建；虚拟环境**绑定解释器版本**，换版本只能删掉重建，不能只改 `pyvenv.cfg`）
- 激活命令：`.\.venv\Scripts\Activate.ps1`
  （若报执行策略错误，先执行：`Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass`）
- 安装依赖统一用 **虚拟环境自己的 pip**，别直接敲 `pip`（会装到全局 Python）：
  `.\.venv\Scripts\python.exe -m pip install <包名>`
- **装包走国内镜像**（直连 pypi.org / python.org 很慢）：
  `.\.venv\Scripts\python.exe -m pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple`
- 已装依赖：`pandas 3.1.1`、`numpy 2.5.5`、`matplotlib 3.11.2`、`openai 3.59.0`、`python-dotenv 1.2.4`（另含 `python-dateutil`、`tzdata`、`pillow`、`contourpy`、`fonttools` 等 matplotlib 依赖）
- 环境变量 / 密钥：智谱 API Key 存在项目根 `.env` 的 `ZHIPU_API_KEY`（已 `.gitignore`）。VS Code 若提示 `python.terminal.useEnvFile`，**无需开启**（本项目用 `python-dotenv` 在代码里读）。
- 已装开发工具：`ruff 0.17.6`（lint + format 一体，配置见 `ruff.toml`）。统一用虚拟环境执行：
  - `.\.venv\Scripts\python.exe -m ruff check .`（只查）；加 `--fix` 自动修可修项
  - `.\.venv\Scripts\python.exe -m ruff format .`（自动排版）
- 注意：**ruff 会在项目下生成 `.ruff_cache/` 缓存目录**，属正常现象，建议加入 `.gitignore`。
- 注意：**IDE 可能会在检测到 `requirements.txt` + 新解释器时自动安装依赖**，所以 `pip install` 有时会报 `Requirement already satisfied`（包已被 IDE 提前装好），不必惊慌。

## 七、协作约定

- 教学类任务优先「先让学习者自己试，卡住再讲」，避免直接给答案。
- 涉及改代码时，先说明改哪一步、为什么，再动手。
- **终端命令逐条确认，不要连着跑**：先贴出要执行的命令 + 说明目的，等学习者放行后再执行；一步一个动作，方便他跟上节奏（尤其涉及下载安装、批量改动的命令）。
- 多步骤任务先**拆成细颗粒的小动作**再开始（例：装依赖拆成 ①看现状 ②改 `requirements.txt` ③安装 ④验证版本 ⑤记录到 AGENTS.md）。
- 保持简体中文交流。

## 八、练习复盘与改进建议（滚动记录）

> 用途：沉淀每次练习中暴露的「Java 思维残留」和习惯问题，供后续讲解时针对性提醒。
> 状态图例：✅ 已改 / ⚠️ 部分改 / ❌ 未改

### 练习 A（按产品汇总销售额）— 复盘

**初始实现**：把 `total_amount_by_city` 复制改成 `total_amount_by_product`，未抽象。
**最终结果**：泛化为 `total_amount_by_key(rows, by_key)`，并完成分层重构。功能正确。

#### 暴露的问题

1. **❌→✅ 计算与输出混在一层**：函数签名成了 `-> None` 且内部 `print`，破坏了复用与可测试性。
   - Java 类比：Service 方法里直接 `System.out.println` 而不返回数据。
   - 纠正结果：计算层只 `return dict`；打印收敛到 `main` 的 `show(title, totals)`。
2. **❌→✅ 命名是 Java 驼峰**：`totalsByKey` → 改为蛇形 `totals_by_key`。
3. **❌→✅ 参数被遮蔽**：`for by_key, total in ...` 覆盖了函数参数 `by_key` → 循环变量改名 `name` / `key`。
4. **❌→✅ 用复制粘贴代替抽象**：把 `print` 从函数挪出后，在 `main` 里写了两遍（「共读取」打印两次、排序+打印循环复制两份）。
   - 说明「重复 → 立刻抽函数」的意识尚未内化；提示后才抽出 `show`。
5. **❌→✅ 类型注解的 Java 味**：一度写成 `return dict[str, float](totals_by_key)`（直译 Java 的 `new HashMap<K,V>(map)`）。
   - 正确写法：`return dict(totals_by_key)`。**Python 注解只在静态层，不参与运行时**。（后续已修正为正确写法）
6. **⚠️→✅ PEP 8 细节**：逗号后缺空格（`rows,"city"`）；顶层 `def` 之间空行数不足（应为 2）；注释被挤进循环体内；`show` 未写类型注解，与其他函数风格不统一。（均已修正）
7. **✅ defaultdict 未泄漏**：改回 `return` 时保留了「包一层」的写法（没有直接把 `defaultdict` 抛出去），只是包的方式带了 Java 味，见第 5 条。

#### 后续建议（教学重点）

- **强化「分层」直觉**：先问「这个函数是算数据还是展示数据？」，两者不许混。
- **重复即抽象**：出现第二份相同代码时先停下来抽函数，而不是再抄一遍。
- **元注解意识**：Python 里类型注解 ≈ 文档 + 静态检查，不当运行时类型标记用。
- **风格外包给工具**：后续引入 `ruff`（含 format/check 一体）替代手工抠 PEP 8，把精力放在设计上。
- **继续保持**：抽象/泛化的直觉（练习 A 主动做了参数化）和「先自己试、卡住再问」的节奏是有效的，继续沿用。

### 练习 B（平均单笔金额最高的城市）— 复盘

**题目**：在一遍遍历里同时累加「总额」和「笔数」，返回平均单笔金额最高的城市。
**最终结果**：`highest_avg_order_amount_city(rows)` → 总金额 ÷ 订单数，输出「上海」，正确。

#### 暴露的问题

1. **❌→✅ `max(dict)` 漏了 `.items()`**：写成 `max(avg_by_city, key=lambda kv: kv[1])`，于是遍历的是**键**，`kv[1]` 变成取城市名第二个汉字，实际在比 Unicode 码点。因「海」码点恰好最大才输出正确，属于**凑巧蒙对**。
   - 与练习 A 中 `sorted(dict)` 的坑同源：`sorted` / `max` 作用在 dict 上只给键。
   - 教训：**改这类 bug 要连带检查同一个知识点上的所有调用点**。
2. **❌→✅ `.items()` 加了却漏 `[0]`**：`max` 返回的是元素本身（元组 `('上海', 5198.33)`），不是城市名，导致 main 打出带引号括号的元组；期间返回注解还一度错标成 `dict[str, float]`。
   - 根因：把 `sorted` 的用法（返回列表、可解包）直接套到了 `max`（返回单元素）。
3. **❌→✅ 回退：print 又写回计算层**：在 `highest_avg_order_amount_city` 内部加 `print` 打印每个城市的均值，重犯练习 A 已纠正过的毛病（计算层只返回数据）。
4. **❌→✅ 用状态机代替两遍循环**：写 `step += 1` + `if step == len(rows):` 才在循环内部做平均，属于「怕遍历两遍」的过度设计，且 `rows` 为空时 `max` 会抛 `ValueError`。
   - 前后改了 3 轮才拆成「第一遍累加 / 第二遍求平均」。**提示两次仍不动**，说明「不要引入状态机」这一点还没内化。
5. **❌→✅ 冗余数据结构 `citys: set`**：与 `amount_by_city` 的 keys 完全重复；且 `set` 无序，导致中间打印的城市顺序不稳定。
6. **⚠️→✅ 命名与算法口径不一致**：中途把累加项从「件数」改成「订单数」（口径变成平均单笔金额），但函数名与打印文案仍写着「平均单价」，名实不符；提示后已统一为「平均单笔订单金额」。
7. **⚠️→✅ `avg_by_city` 用 `defaultdict` 但每个键都会显式赋值**：此处「缺键兜底」特性用不上，普通 `{}` 就够。主动追问「缺键兜底具体是啥、怎么改」后理解到位，最终改用 **dict 推导式**一次生成。
8. **⚠️→✅ PEP 8 残留**：推导式里 `city:total_amount_by_city[city]` 冒号后缺空格（应为 `city: total_amount_by_city[city]`），与其他处风格不一致。（已修正）

#### 做对的地方

- 一次遍历里**同时**累加总额与订单数（符合题目核心要求）。
- 命名全部 snake_case，无 Java 驼峰。
- 写了 docstring；`show` 补上了 `-> None` 类型注解（上一轮建议落实）。
- **主动追问不熟悉的概念**：对 `defaultdict` 的「缺键兜底」和 dict 推导式语法分别追问「具体是啥、怎么改」，然后真正落到代码上——这个「不懂就问到底 + 立刻改」的习惯值得保持。

#### 后续建议（教学重点）

- **「配对的 API 要成对记」**：`sorted`↔列表解包 / `max`↔取 `[0]`；dict 上的聚合一律先想 `.items()`。
- **修 bug 顺手扫同类点**：根因修对了不代表调用侧改全了（`.items()` 修了、`[0]` 漏了）。
- **优先平铺的循环，别造状态机**：Python 里两个简单的 `for` 比 `step` 计数清晰；不要带着「少遍历一遍」的性能洁癖写脚本。
- **不加重复的数据结构**：已有 `dict` 的 keys 就别再维护一个 `set`，一份数据一个来源。
- **命名跟着算法口径走**：指标口径变了（单价 → 单笔金额），名字和文案必须同步改。
- **容器按需选**：只在 `+=` 累加场景用 `defaultdict`（要读旧值→需兜底）；`=` 直接赋值一律普通 `{}`。
- **遇到新语法先要「等价循环版」**：看到推导式/链式写法先在心里翻成普通 `for`，对上了再用——这是从 Java 过渡到 Python 的安全路径。

### 练习 C（用 pandas 重写三个统计）— 复盘

**题目**：在 `src/analyzer_pd.py` 里用 pandas 重写 `load_sales` / `total_amount_by_key` / `highest_avg_order_amount_city`，与手写版（`analyzer.py`）输出逐项对比。
**最终结果**：三处全部跑通，输出与手写版**一致**（城市/产品汇总、平均单笔最高的城市=上海）。核心收获：向量化取代循环、`groupby` + `idxmax` 取代手写聚合。

#### 暴露的问题

1. **❌→✅ `Series.groupby("列名字符串")` 报 `KeyError: 'city'`**：`total_amount = df["amount"] * df["quantity"]` 得到的是「**脱离原表的独立 Series**」，再 `total_amount.groupby("city")` 时，pandas 会去这个 Series 自己的 **index**（0~9）里找名为 `city` 的标签 → 找不到。
   - 根因：`groupby` 的分类依据必须是**真实存在的一列**；把临时列抠成独立 Series 后，它和「城市」的关系只剩 index 对齐。
   - 正确：`total_amount.groupby(df["city"])`（把分类列 Series 显式传进去），或留在 DataFrame 上 `df.groupby("city")[...]`。
2. **❌→✅ 一行长链没盯住类型 → `TypeError: unsupported operand type(s) for *: 'int' and 'dict'`**：写成 `df["amount"] * df["quantity"].groupby(df["city"]).mean().to_dict()`。
   - 双重错误：(a) **优先级**——`.` 高于 `*`，右边整串先算成 **dict**，再 `Series * dict` 直接炸；(b) **口径错**——`.mean()` 算的是「平均件数」，题目要的是「**平均单笔订单金额**」= 总额 ÷ 订单数。
3. **❌→✅ 又退回手写老路**：修完长链后仍 `.to_dict()`，再用 `max(avg_by_city.items(), key=lambda kv: kv[1])[0]` 取最大城市——正是练习 B 的手写写法。
   - 要害：**`.to_dict()` 等于「退出 pandas 世界」**，`idxmax` 等向量化能力全失效。既然引入了 pandas，就该留 Series 上用 `idxmax()` 一步到位。
   - 最终版四行：`total`（groupby 求和）/ `count`（groupby `size()`）/ `total / count`（按 index 对齐相除）/ `avg.idxmax()`。

#### 做对的地方

- `total_amount_by_key` 一份代码吃下「城市 / 产品」两个维度（泛化再次奏效）。
- 最终用四步平铺落地，没有再写 `for` 循环，落到了「不留 Series 之外的手写聚合」。

#### 后续建议（教学重点）

- **改一行之前先问「这一步现在是什么类型」**（Series？dict？标量？），长链尤其要盯。
- **别把 Series 转成 dict 再手写聚合**：留在 Series 上用 `.sum()` / `.size()` / `.idxmax()`。
- **`groupby` 的分类依据要显式**：字符串列名只在 DataFrame 上有效；对独立 Series 要传「那一列 Series」。
- **运算符优先级**：`.` > `*`；长表达式必要时加**括号**把「先算哪块」写清楚。

### 练习 D（matplotlib 可视化）— 复盘

**题目**：新建 `src/chart.py`，写 `bar_chart(title, totals, out_path, xlabel)`，把「按城市 / 按产品销售额」画成柱状图存到 `charts/`；再做三项优化（柱子按金额**降序**、柱顶标数值、x 轴标签不写死）。
**最终结果**：`charts/overview.png`（城市 / 产品**两子图并排**）正常生成，`ruff check` 全绿，程序输出不变；函数后续重构为 `_draw_bar` + `bar_charts`（见下方「打磨阶段」）。

#### 做对的地方

- **分层清晰**：`bar_chart` 只吃 `dict`，与手写版 / pandas 版计算层完全解耦——展示层不关心数据是谁算的，两个版本的 `totals` 都能喂。
- **主动处理中文乱码**：按提示加了 `plt.rcParams["font.sans-serif"] = ["Microsoft YaHei"]` + `plt.rcParams["axes.unicode_minus"] = False`（否则标题/城市名全是方框）。
- **mkdir 兜底**：`out_path.parent.mkdir(parents=True, exist_ok=True)`，目录不存在也能存。
- 三项优化（降序排序 / `plt.bar_label` / `xlabel` 参数化）一次到位，两个调用点都没漏。

#### 暴露的问题 / 可改进

1. **⚠️→✅ 产物路径落错地方**：一开始用 `DATA_FILE.parent / "chart"`，落到了放源数据的 `data/chart/`。根因是**借 `DATA_FILE.parent` 反推别的路径**，语义不对。
   - 纠正：抽 `ROOT = Path(__file__).resolve().parent.parent`，`DATA_FILE` 与 `charts/` 都从 `ROOT` 拼——**一处定义根目录、多处复用**。
2. **⚠️→✅ import 归组**：`from chart import bar_chart` 被单独分了一组。`chart` 与 `analyzer` 一样是**本项目模块**，属同一组、按字母排最后——`ruff --fix` 自动纠正。
3. **⚠️ 位置参数易读性**：`bar_chart(..., ROOT / "charts" / "city_sales.png", "城市")` 末尾两个位置参数并排，读起来要愣一下；建议 `xlabel="城市"` 用**关键字**传。

#### 后续建议（教学重点）

- **路径从「根」推**：定义 `ROOT` 常量，别从 `DATA_FILE` 这种具体文件反推父目录。
- **源数据与产物分目录**：`data/` 只放输入，`charts/`（或 `output/`）放输出，并在 `.gitignore` 里忽略生成物。
- **展示层只吃纯数据**：绘图/打印函数接收 `dict` / 列表，不依赖具体数据来源模块。
- **关键字参数**：调用点参数一多，`xlabel="城市"` 比裸位置参数可读得多。

#### 打磨阶段（A-1 / A-2 / A-3）补充

**新增掌握**：`color=` 十六进制配色、`ax.set_ylim(0, max*1.15)`（柱状图从 0 起 + 顶部留白）、`plt.subplots` 显式 Figure/Axes API、`fig.tight_layout()`、`zip(..., strict=True)` 配对、尾随逗号惯例；**A-3 折线**：`pd.to_datetime` 把字符串列转日期类型、`groupby(...).sum().sort_index()` 画时间序列、`ax.plot(x, y, marker="o")`、`ax.tick_params(axis="x", rotation=45)`，以及「折线 x 轴用纯标签列表」同样贯彻展示层解耦。

**暴露的问题**：

1. **❌→✅ 死代码 `zip(axes, panels)`**：`zip` 是**惰性**的，独立成句＝什么都没做，还触发 `B905`。根因是「两种循环写法（`enumerate` / `zip`）混着写，写完没收干净」。
2. **❌→✅ 拆函数时丢了 `mkdir` 兜底**：`bar_chart` 拆成 `_draw_bar` + `bar_charts` 后，`out_path.parent.mkdir(...)` 两边都没搬过去。**重构时容易漏掉「与主逻辑无关但必要的边角逻辑」**（建目录 / 日志 / 关闭资源）。
3. **❌→✅ 调用侧未同步**：`chart.py` 改了，但 `main.py` 还留着两次旧的 `bar_chart(...)` 调用、缩进没对齐（`E501`）。**改了被调用函数的签名，必须同步所有调用点**。
4. **⚠️ 主动求证新符号**：「`#FFFFFF` 是啥颜色」「这行末尾咋还有个逗号」——对不认识的写法**主动问到底**，习惯很好，保持。

**后续建议（教学重点）**：

- **重构 checklist**：搬代码时逐项确认「原来的副作用（建目录 / 存图 / `close`）都搬到了哪里」。
- **改签名先搜调用点**：改函数名/签名后搜一遍旧名字，确保调用侧全改。
- **惰性 API 要「消费」**：`zip` / 生成器 / `map` 不给它加消费动作（`for` / `list(...)`）就不会执行。

> **A-3 说明**：本小节由助手直接实现（学习者说「请继续」），需重点消化两点——① **先 `pd.to_datetime` 再 `groupby`**（字符串排序对日期不可靠）；② **折线的 `points` 仍是纯列表** `[(日期, 销售额), ...]`，展示层不碰 pandas。

#### 打磨阶段 B（dashboard + `output/` 导出）补充

**说明**：本小节同样由助手直接实现（学习者选「你直接改，我读代码」）。

**新增掌握**：

- **`plt.subplots(2, 2)`** 返回的 `axes` 是 **2D 数组**，用 `axes[行, 列]` 取子图；`figsize` 控制整块画布尺寸（≈ Java `int[2][2]`）。
- **文本卡**：`ax.axis("off")` 关坐标轴、`ax.text(x, y, s, ha=, va=)` 写字；坐标是 **0~1 的轴内相对比例**（不是数据坐标）；`linespacing` 控行距。
- **导出**：`csv.writer(f).writerows(rows)` 写 CSV；`encoding="utf-8-sig"`（带 BOM）解决 Excel 打开中文乱码，`newline=""` 防 Windows 下每行多空行；`json.dumps(data, ensure_ascii=False, indent=2)` 写 JSON。
- **CSV vs JSON 选型**：扁平二维表用 CSV（Excel 友好），嵌套结构用 JSON（程序/前端友好）。

**关键设计（延续分层）**：把折线也抽成 `_draw_line(ax, ...)`，与 `_draw_bar` **对称**——`line_chart`（单图）与 `dashboard`（组合图）复用同一份绘制逻辑；新增的导出层 `exporter.py` 与 `chart.py` 一样**只吃纯数据**，与 pandas 解耦。

**已消化（2026-11-28）**：`utf-8-sig` 在文件头写 BOM（`EF BB BF`），是给「不肯问编码的读者」（Excel 双击打开 CSV 时按 GBK 猜）的编码声明；读时会自动剥掉 BOM，而 `utf-8` 读带 BOM 文件会残留 `\ufeff`。所以 **CSV 用 `utf-8-sig`、JSON 用 `utf-8`**（`json.loads` 见 BOM 会报错）。`newline=""` 关掉文本文件的换行转换：`csv.writer` 自己按 RFC 4180 输出 `\r\n`，若文件对象再把 `\n` 转成 `\r\n`，Windows 上就变成 `\r\r\n` → Excel 每行之间多一个空行。已用字节验证：产物 CSV 头是 `EF BB BF`、行尾是单个 `0D 0A`。


