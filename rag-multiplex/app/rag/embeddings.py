import os
from openai import OpenAI

def get_embeddings(text: str):
    # 念のためリストを強制排除
    if isinstance(text, list):
        text = " ".join(text)

    client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

    res = client.embeddings.create(
        model="text-embedding-3-large",
        input=text,
    )

    # res.data が複数返る場合に備えて「最初だけ必ず使う」
    if len(res.data) > 1:
        print(f">>> WARNING: embedding returned multiple chunks ({len(res.data)}) - using first only")

    emb = res.data[0].embedding
    print(">>> embedding dim =", len(emb))
    return emb
