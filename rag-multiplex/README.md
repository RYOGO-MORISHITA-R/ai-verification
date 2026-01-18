# ai-verification

**ai-verification** は、複数の LLM（ChatGPT / Gemini / Claude）を  
**共通の RAG 基盤上で検証・比較するための AI 検証環境**です。

- RAG（Retrieval Augmented Generation）
- UI からの問い合わせデモ
- FAQ・仕様書・プログラムコードの取り込み
- Docker による再現性の高い環境構築

を目的とした PoC（Proof of Concept）向けプロジェクトです。

---

## 🚀 Features

- 🔍 **RAG（検索＋生成）を備えた問い合わせ AI の最小実装**
- 🔄 **ChatGPT / Claude / Gemini を切り替えて比較**
- 📝 **FAQ・仕様書・コードを種類別に読み込み・埋め込み**
- 🌐 **UI で質問 → 回答 → 引用コンテキストを表示**
- 🐳 **Docker で再現性のある検証環境を提供**

---

## 📁 Directory Structure
```text
ai-verification/
└── rag-multiplex/
    ├── app/
    │ ├── main.py # FastAPI 本体（UI + /ask API）
    │ ├── ingest.py # ドキュメント取り込み（種類別処理）
    │ ├── models/ # 各LLMのラッパー（GPT / Claude / Gemini）
    │ │ ├── gpt.py
    │ │ ├── claude.py
    │ │ └── gemini.py
    │ ├── rag/ # RAG関連（Retriever / Prompt / Embedding）
    │ │ ├── retriever.py
    │ │ ├── splitter.py
    │ │ └── embeddings.py
    │ ├── static/ # UIファイル
    │ │ └── index.html
    │ └── utils/ # 共通処理
    │   └── file_loader.py
    │
    ├── docs/ # RAG用データソース
    │ ├── faq/ # FAQ（Q&A形式）
    │ ├── specs/ # 仕様書（設計書・API仕様など）
    │ └── code/ # プログラムファイル（PHP/Python など）
    │
    ├── chroma/ # ChromaDB（ベクトルDB）の永続化領域
    │
    ├── Dockerfile # コンテナ化設定
    ├── docker-compose.yml # Docker起動設定
    ├── requirements.txt # Pythonライブラリ一覧
    └── README.md # rag-multiplex モジュール説明
```
---

## 🧠 About rag-multiplex

`rag-multiplex` は、本リポジトリの中核となる **RAG + 複数LLM切替モジュール**です。

### できること

- ドキュメント（FAQ/仕様書/コード）をベクトル化して ChromaDB に格納
- 質問に対して類似文書を検索し LLM にコンテキストとして渡す
- ChatGPT / Claude / Gemini を切替えて回答品質を比較
- ブラウザ UI から簡単に試せる問い合わせデモ

---

## 🐳 How to Run (Docker)

### 1. APIキーを環境変数で設定
export OPENAI_API_KEY=xxxx
export ANTHROPIC_API_KEY=xxxx
export GOOGLE_API_KEY=xxxx


### 2. Docker 起動
cd ai-verification/rag-multiplex
docker-compose up --build

docker-compose down
docker-compose build --no-cache
docker-compose up -d

### 3. 起動後アクセス
http://localhost:8000


→ UI が表示され、質問を入力すると  
回答と引用コンテキストが返ってきます。

---

## 📥 How to Add Documents

### 📌 種類別に docs ディレクトリへ配置
```text
docs/
├ faq/ → FAQ形式の短文データ
├ specs/ → 説明文・仕様書・設計書
└ code/ → プログラムコード（PHP/Python など）
```

### 📌 取り込み（埋め込み）実行
python app/ingest.py
または
docker compose exec rag python app/ingest.py

→ docs 以下のファイルが ChromaDB に登録されます。
※ファイル修正するたびに実行が必要になります。
---

## 🧪 LLM Switching
`/ask` API のパラメータでモデルを選択します。
{
"query": "退会方法を教えて",
"model": "gpt" | "claude" | "gemini"
}
