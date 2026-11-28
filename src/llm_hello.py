"""最小示例：调用智谱 GLM-4.7-Flash，问一句话并打印回答。

运行方式（在项目根目录下）：python src/llm_hello.py
"""

import os
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI

ROOT = Path(__file__).resolve().parent.parent  # 项目根

# 读项目根的 .env，把里面的 ZHIPU_API_KEY 装进环境变量（≈ 读 application.yml 里的配置）
load_dotenv(ROOT / ".env")

# 构造客户端：后面所有请求都用它发（≈ Java 里拿到一个可复用的 Connection 对象）
client = OpenAI(
    api_key=os.environ["ZHIPU_API_KEY"],  # 从环境变量读，绝不把 key 写死在代码里
    base_url="https://open.bigmodel.cn/api/paas/v4",  # 智谱的接口地址（OpenAI 兼容）
)


def main() -> None:
    """发一条消息给模型，打印它的回答。"""
    response = client.chat.completions.create(
        model="glm-4.7-flash",  # 用哪个模型
        messages=[
            {"role": "user", "content": "用一句话介绍你自己"},
        ],
    )
    # response.choices 是候选回复列表，取第 0 个的正文
    print(response.choices[0].message.content)


if __name__ == "__main__":
    main()
