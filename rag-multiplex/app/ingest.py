import os
import re
import chromadb
from utils.file_loader import load_documents  # 全ファイル形式対応ローダー

CHROMA_DIR = "./chroma"
DOCS_DIR = "./docs"
COLLECTION_NAME = "rag-multiplex"


def split_by_screen(text: str):

    screens = []
    current = None

    for line in text.splitlines():
        line = line.strip()
        if not line:
            continue

        if re.match(r"^\d+．.+", line):
            if current:
                screens.append(current)

            current = {
                "screen": line,
                "content": []
            }
            continue

        if current:
            current["content"].append(line)

    if current:
        screens.append(current)

    return screens


def ingest():

    # -------------------------
    # 1. ChromaDB 初期化
    # -------------------------
    client = chromadb.PersistentClient(path=CHROMA_DIR)
    collection = client.get_or_create_collection(COLLECTION_NAME)

    # -------------------------
    # 2. docs 以下の全ファイルを取得
    # -------------------------
    documents = load_documents(DOCS_DIR)
    print(f"Found {len(documents)} documents to ingest.")

    # -------------------------
    # 3. ChromaDB に投入（画面単位）
    # -------------------------
    for path, text in documents:
        screens = split_by_screen(text)

        # 画面が取れなかったファイル（規約・PPTなど）は丸ごと1件
        if not screens:
            doc_id = os.path.basename(path)
            collection.add(
                documents=[text],
                metadatas=[{
                    "source": path,
                    "screen": "FULL_DOCUMENT"
                }],
                ids=[doc_id],
            )
            continue

        for idx, screen in enumerate(screens):
            body = "\n".join(screen["content"]).strip()
            if not body:
                continue

            doc_id = f"{os.path.basename(path)}-{idx}"

            # デバッグ出力（最初の数件だけ）
            if idx < 2:
                print("==== INGEST SCREEN ====")
                print(f"[FILE] {path}")
                print(f"[SCREEN] {screen['screen']}")
                print(body[:500])
                print("=======================")

            collection.add(
                documents=[body],
                metadatas=[{
                    "source": path,
                    "screen": screen["screen"]
                }],
                ids=[doc_id],
            )

    print("Ingest completed.")


if __name__ == "__main__":
    ingest()
