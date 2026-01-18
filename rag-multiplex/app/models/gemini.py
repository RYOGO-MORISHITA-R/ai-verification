from google import genai
import os

def call_gemini(
    user_query: str,
    context: str,
    system_prompt: str | None = None
) -> str:
    client = genai.Client(api_key=os.getenv("GOOGLE_API_KEY"))

    prompt = ""

    if system_prompt:
        prompt += system_prompt + "\n\n"

    prompt += f"""
以下は参考資料です。
回答は必ずこの内容に基づいてください。

【参考資料】
{context}

【質問】
{user_query}
"""

    res = client.models.generate_content(
        model="gemini-2.0-flash",
        contents=prompt
    )

    return res.text
