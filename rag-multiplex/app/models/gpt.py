import os
from openai import OpenAI

def call_gpt(
    user_query: str,
    context: str,
    system_prompt: str | None = None
) -> str:
    client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

    messages = []

    # system prompt（条件付き）
    if system_prompt:
        messages.append({
            "role": "system",
            "content": system_prompt
        })

    # RAGコンテキスト（常に system）
    messages.append({
        "role": "system",
        "content": f"以下は参考資料です。回答は必ずこの内容に基づいてください。\n\n{context}"
    })

    # ユーザー質問
    messages.append({
        "role": "user",
        "content": user_query
    })

    res = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=messages,
    )

    return res.choices[0].message.content
