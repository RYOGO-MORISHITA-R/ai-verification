FROM python:3.10-slim

# 作業ディレクトリ
WORKDIR /app

# 依存パッケージを先に入れる
COPY requirements.txt /app
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt

# プロジェクトファイル一式をコピー
COPY . /app

# FastAPI のポート
EXPOSE 8000

# 起動コマンド
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
