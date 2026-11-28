"""pytest 共享配置：让测试能 import 到 src/ 下的模块。

本项目是「脚本式」布局（src/ 里都是可直接运行的模块，没做成 package），
所以跑测试前要把 src/ 加进模块搜索路径（≈ Java 把源码目录加进 classpath）。
conftest.py 会被 pytest 自动加载，不用手动 import。
"""

import sys
from pathlib import Path

SRC = Path(__file__).resolve().parent.parent / "src"
sys.path.insert(0, str(SRC))
