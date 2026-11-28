"""LLM 客户端封装：统一读 key、建客户端，并带重试地发一轮对话。

其它脚本只需 `from llm import chat`，不用各自重复样板代码。
"""

import os
import time
from collections.abc import Iterator
from pathlib import Path

import openai
from dotenv import load_dotenv
from openai import OpenAI

ROOT = Path(__file__).resolve().parent.parent  # 项目根
load_dotenv(ROOT / ".env")

MODEL = "glm-4.7-flash"

# 客户端建一次即可复用（≈ 维护一个可复用的连接/客户端）
_client = OpenAI(
    api_key=os.environ["ZHIPU_API_KEY"],
    base_url="https://open.bigmodel.cn/api/paas/v4",  # 智谱的接口地址（OpenAI 兼容）
)

# 这些错误"重试一下可能就好了"：限流(429) / 网络抖动 / 服务端 5xx
_RETRYABLE_ERRORS = (
    openai.RateLimitError,
    openai.APIConnectionError,
    openai.InternalServerError,
)


def _create(messages: list[dict], max_retries: int = 4, **kwargs):
    """发一轮请求，返回原始 response；遇限流/网络错误自动重试（指数退避 1、2、4 秒）。"""
    # **kwargs 是"透传"：上层多传的关键字参数（如 response_format、tools）原样转给底层 create。
    # 注意 ** 有两面：定义处 **kwargs 把关键字参数"打包"成 dict；
    # 调用处 **kwargs 再把 dict"拆包"成 名字=值。
    for attempt in range(max_retries):
        try:
            return _client.chat.completions.create(model=MODEL, messages=messages, **kwargs)
        except _RETRYABLE_ERRORS as err:
            if attempt == max_retries - 1:
                raise  # 最后一次还是失败，就别等了，把异常抛出去
            wait = 2**attempt  # 1 → 2 → 4 秒，越等越久
            print(f"调用失败（{type(err).__name__}），{wait} 秒后重试……")
            time.sleep(wait)


def chat(messages: list[dict], max_retries: int = 4, **kwargs) -> str:
    """发一轮对话，只取回复文本（日常问答用这个就够）。"""
    response = _create(messages, max_retries, **kwargs)
    return response.choices[0].message.content


def chat_raw(messages: list[dict], max_retries: int = 4, **kwargs):
    """发一轮对话，返回完整 response（要读 tool_calls 时用）。"""
    return _create(messages, max_retries, **kwargs)


def chat_stream(messages: list[dict], max_retries: int = 4, **kwargs) -> Iterator[str]:
    """流式对话：一小段一小段地产出回复（边生成边打印用）。

    重试只覆盖「建立连接」这一步。一旦开始收数据就不再重试——
    中途断流重来会把前半段内容重复播一遍（对比：非流式出错时整段重来是安全的）。
    """
    stream = _create(messages, max_retries, stream=True, **kwargs)
    for chunk in stream:
        if not chunk.choices:  # 有的 chunk 只带用量统计，没有 choices
            continue
        piece = chunk.choices[0].delta.content
        if piece:  # 首尾 chunk 的 content 常常是 None，跳过
            yield piece
