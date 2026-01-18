from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
import os
import traceback

from app.rag.retriever import get_context
from app.models.gpt import call_gpt
from app.models.claude import call_claude
from app.models.gemini import call_gemini


# =========================
# System Prompts
# =========================
BASE_SYSTEM_PROMPT = """
あなたは業務仕様書・画面設計書をもとに回答するアシスタントです。

- 回答は必ず参考資料（RAGコンテキスト）に基づいてください
- 資料に存在しない内容は推測で補完しないでください
- ユーザーの質問意図に応じて、簡潔または詳細に回答してください
"""

FORMAT_SYSTEM_PROMPT = """
【出力形式ルール：画面レイアウト完全再現】

あなたの出力は「文章説明」ではなく、
設計書に掲載されている画面レイアウトを視覚的に再現する成果物です。

■ 基本方針（最重要）
- 設計書に掲載されている画面キャプチャ・レイアウト図に
  見えている「色・配置・強調」はすべて仕様です
- 色は装飾ではなく意味を持つUI要素として扱ってください

■ 見出し構成（固定）
## 画面名
### 概要
### 画面構成
### 主な表示項目
### 補足・注意事項（あれば）

■ 画面イメージ表現ルール
- 実画像ファイルが存在しない場合、<img> タグは禁止
- HTML + CSS により画面を直接描画してください
- Markdown プレビュー上で「画面」に見えることを必須条件とします
- ```html 等のコードブロックは **絶対に使用しない**

■ 使用可能要素
- HTML: <div>, <table>, <thead>, <tbody>, <tr>, <th>, <td>, <span>
- CSS: style 属性 / <style> タグ（簡易）

■ 色指定ルール（厳守）
- 設計書の画面キャプチャに見える色（黒ヘッダ、青枠、赤ラベル）をそのまま再現してください
- 設計書上で確認できる色は必ず再現すること
  - 黒系ヘッダ背景（例: #222, #333）
  - 青系の強調色・枠線（例: #004bff, #005eff）
  - 赤背景の「あり」表示（例: #e53935）
  - グレー背景の「なし」表示（例: #444, #666）
- 色が視認できる場合、それは仕様であり省略不可

■ 一覧画面の必須表現
- table を使用すること
- 列数・列順は設計書どおり
- セル内の「あり / なし」「H / M / L」等は
  背景色付きブロックとして表現すること

■ 禁止事項
- IMAGE_PLACEHOLDER の使用
- 色を省略した簡略表現
- 設計書に存在しない項目・列・文言の創作
- 「サンプル」「イメージ」などの曖昧表現

■ 重要
- RAGコンテキストに存在しない項目名・列名は記述しない
- 不明な場合は省略し、勝手に一般化しない
"""


def needs_markdown_html(query: str) -> bool:
    keywords = [
        "マークダウン",
        "markdown",
        "HTML形式",
        "html形式",
        "画像はHTML",
    ]
    q = query.lower()
    return any(k.lower() in q for k in keywords)


def build_system_prompt(query: str) -> str:
    prompt = BASE_SYSTEM_PROMPT
    if needs_markdown_html(query):
        prompt += "\n" + FORMAT_SYSTEM_PROMPT
    return prompt


# =========================
# FastAPI
# =========================
app = FastAPI()


class Query(BaseModel):
    query: str
    model: str  # "gpt" | "claude" | "gemini"


def check_api_key(model: str):
    if model == "gpt" and not os.getenv("OPENAI_API_KEY"):
        return "OpenAI APIキーが設定されていません。"
    if model == "claude" and not os.getenv("ANTHROPIC_API_KEY"):
        return "Anthropic APIキーが設定されていません。"
    if model == "gemini" and not os.getenv("GOOGLE_API_KEY"):
        return "Google Gemini APIキーが設定されていません。"
    return None


@app.post("/ask")
async def ask_api(q: Query):
    try:
        # 🔹 APIキー確認
        key_error = check_api_key(q.model)
        if key_error:
            return {"error": key_error}

        # 🔹 RAG
        context = get_context(q.query)

        # 🔹 System Prompt
        system_prompt = build_system_prompt(q.query)

        # 🔹 モデル呼び分け
        if q.model == "gpt":
            answer = call_gpt(q.query, context, system_prompt)
        elif q.model == "claude":
            answer = call_claude(q.query, context, system_prompt)
        elif q.model == "gemini":
            answer = call_gemini(q.query, context, system_prompt)
        else:
            return {"error": "不正なモデルです"}

        return {
            "answer": answer,
            "context": context,
        }

    except Exception as e:
        traceback.print_exc()
        return {
            "error": "Internal Server Error",
            "detail": str(e),
        }


app.mount("/", StaticFiles(directory="app/static", html=True), name="static")

