"""多轮对话：在终端里和模型连续聊天，模型能"记得"上文。

运行方式（在项目根目录下）：python src/chat.py
退出：输入 exit 或 quit
"""

from llm import chat_stream


def main() -> None:
    """读入一行 → 追加进历史 → 流式打印回答 → 把完整回答存回历史，循环往复。"""
    # system 消息用来设定"人设 / 规则"，会影响之后每一轮的回答
    messages = [
        {"role": "system", "content": "你说话要简洁明了，每次回答不超过两句话。"},
    ]
    print("开始聊天吧（输入 exit 退出）")
    while True:
        user_input = input("你：")
        if user_input.strip() in {"exit", "quit"}:
            print("再见！")
            break
        messages.append({"role": "user", "content": user_input})

        # 流式输出：模型吐出一点就打印一点，不用等整段生成完
        # end="" 不加换行（否则每个字一行）；flush=True 立刻冲到屏幕（否则憋在缓冲区里）
        print("模型：", end="", flush=True)
        pieces = []
        for piece in chat_stream(messages):
            print(piece, end="", flush=True)
            pieces.append(piece)
        print()  # 整段结束后补一个换行

        # 历史里存"拼好的完整文本"——下一轮要把这条整段发回去，流式只是展示方式
        messages.append({"role": "assistant", "content": "".join(pieces)})


if __name__ == "__main__":
    main()
