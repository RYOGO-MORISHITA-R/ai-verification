import chromadb

CHROMA_DIR = "./chroma"
COLLECTION_NAME = "rag-multiplex"


def normalize_query(query: str) -> str:
    removes = ["教えてください", "とは何ですか", "について"]
    q = query
    for r in removes:
        q = q.replace(r, "")
    return q.strip()

def build_search_queries(normalized: str) -> list[str]:
    """
    Excel画面設計向け・汎用検索クエリ生成
    ※ 特定画面名には依存しない
    """
    queries = [
        normalized,
        f"{normalized} 概要",
        f"{normalized} 画面 概要",
        f"{normalized} 一覧",
        f"1．{normalized}",
        f"1．{normalized} 概要",
        f"{normalized} 画面レイアウト",
    ]

    # 重複除去（順序保持）
    return list(dict.fromkeys(queries))

def get_context(query: str) -> str:
    client = chromadb.PersistentClient(path=CHROMA_DIR)

    try:
        collection = client.get_collection(COLLECTION_NAME)
    except Exception:
        return ""

    normalized = normalize_query(query)
    search_queries = build_search_queries(normalized)

    results = collection.query(
        query_texts=search_queries,
        n_results=20
    )

    if not results or not results.get("documents"):
        return ""

    docs = []
    sources = []

    # documents / metadatas をフラット化
    for doc_list, meta_list in zip(
        results["documents"],
        results.get("metadatas", [])
    ):
        for doc, meta in zip(doc_list, meta_list):
            docs.append(doc)
            if meta and "source" in meta:
                sources.append(meta["source"])

    if not docs:
        return ""

    # 重複除去（順序保持）
    docs = list(dict.fromkeys(docs))
    sources = list(dict.fromkeys(sources))

    # 上限（安全対策）
    MAX_CONTEXT = 10
    docs = docs[:MAX_CONTEXT]

    context = "\n---\n".join(docs)

    # 出典を付与
    if sources:
        context += "\n\n---\n【出典】\n"
        for s in sources:
            context += f"- {s}\n"

    return context


