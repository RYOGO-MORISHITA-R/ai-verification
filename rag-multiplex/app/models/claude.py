import os
from anthropic import Anthropic

def call_claude(
    user_query: str,
    context: str,
    system_prompt: str | None = None
) -> str:
    client = Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))

    system_text = ""

    if system_prompt:
        system_text += system_prompt + "\n\n"

    system_text += f"""
以下は参考資料です。
回答は必ずこの内容に基づいてください。

{context}
"""

    resp = client.messages.create(
        model="claude-3-sonnet-20240229",
        max_tokens=800,
        system=system_text,
        messages=[
            {
                "role": "user",
                "content": user_query
            }
        ],
    )

    return resp.content[0].text
