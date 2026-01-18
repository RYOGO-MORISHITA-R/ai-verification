import os
import openpyxl
import PyPDF2
import pdfplumber
from docx import Document
from pptx import Presentation

# ------------------------------------------------------
# ① テキスト読み込み（.txt, .md, .php, .py など）
# ------------------------------------------------------
def load_text(path: str) -> str:
    try:
        with open(path, "r", encoding="utf-8") as f:
            return f.read()
    except:
        return ""


# ------------------------------------------------------
# ② Excel（.xlsx, .xls）読み込み
# ------------------------------------------------------
def extract_screens_from_excel(ws):
    screens = []
    current_screen = None
    capture_overview = False

    for row in ws.iter_rows(values_only=True):
        for cell in row:
            if not cell:
                continue

            text = str(cell).strip()

            # ① 画面ブロック開始
            if text.startswith(tuple(str(i) + "．" for i in range(1, 50))):
                print(f"[EXCEL SCREEN FOUND] {text}")
                if current_screen:
                    screens.append(current_screen)

                current_screen = {
                    "title": text,
                    "overview": []
                }
                capture_overview = False
                continue

            # ② 概要セクション開始
            if current_screen and text in ("概要", "画面概要", "機能概要"):
                capture_overview = True
                continue

            # ③ 概要本文
            if capture_overview and current_screen:
                if text.endswith(("一覧", "項目", "条件", "操作", "ボタン")):
                    capture_overview = False
                else:
                    current_screen["overview"].append(text)

    if current_screen:
        screens.append(current_screen)

    return screens

def load_excel(path: str) -> str:
    wb = openpyxl.load_workbook(path, data_only=True)
    html = []
    file_name = os.path.basename(path)

    html.append(f"<h1>{file_name}</h1>")

    for sheet_name in wb.sheetnames:
        ws = wb[sheet_name]
        screens = extract_screens_from_excel(ws)

        for screen in screens:
            if screen["overview"]:
                html.append(f"<h2>{sheet_name}</h2>")
                html.append(f"<h3>{screen['title']}</h3>")
                html.append("<h4>概要</h4>")
                html.extend(screen["overview"])

    return "\n".join(html)

# ------------------------------------------------------
# ③ Word（.docx）読み込み
# ------------------------------------------------------
def load_word(path: str) -> str:
    try:
        doc = Document(path)
        text = "\n".join([p.text for p in doc.paragraphs])
        return text
    except:
        return ""


# ------------------------------------------------------
# ④ PDF（PyPDF2）軽量版
# ------------------------------------------------------
def load_pdf_pypdf2(path: str) -> str:
    try:
        reader = PyPDF2.PdfReader(path)
        text = ""
        for page in reader.pages:
            text += page.extract_text() or ""
        return text
    except:
        return ""


# ------------------------------------------------------
# ⑤ PDF（pdfplumber）高精度版
# ※ 表やレイアウトがある資料に最適
# ------------------------------------------------------
def load_pdf_plumber(path: str) -> str:
    try:
        text = ""
        with pdfplumber.open(path) as pdf:
            for page in pdf.pages:
                text += page.extract_text() or ""
        return text
    except:
        return ""


# ------------------------------------------------------
# ⑥ docs 以下のファイルをすべて読み込む
#     → ingest.py から呼ばれる
# ------------------------------------------------------
def load_documents(base_path: str = "/app/docs") -> list[tuple[str, str]]:
    """
    return [(file_path, text), ...]
    """
    documents = []

    for root, _, files in os.walk(base_path):
        for file in files:
            print(f"[FOUND FILE] '{file}'")

            filename = os.path.basename(file)

            if filename.startswith("~$"):
                print(f"[SKIP TMP FILE] {filename}")
                continue

            lower = filename.lower()
            filepath = os.path.join(root, filename)

            text = ""

            # ---- テキスト系 (.txt, .md, .php, .py) ----
            if lower.endswith((".txt", ".md", ".php", ".py")):
                text = load_text(filepath)

            # ---- Excel ----
            elif lower.endswith((".xlsx", ".xls")):
                text = load_excel(filepath)

            # ---- Word ----
            elif lower.endswith(".docx"):
                text = load_word(filepath)

            # ---- PDF----
            elif lower.endswith(".pdf"):
                # まず pdfplumber（高精度）
                text = load_pdf_plumber(filepath)
                # もし取れなければ PyPDF2（保険）
                if not text:
                    text = load_pdf_pypdf2(filepath)

            # ---- PowerPoint ----
            elif lower.endswith(".pptx"):
                print(f"[LOAD PPTX] {filepath}")
                text = load_pptx(filepath)
                print(f"[PPTX TEXT LENGTH] {len(text)}")

            if text:
                documents.append((filepath, text))

    return documents


# ------------------------------------------------------
# ⑥ PowerPoint（.pptx）読み込み
# ------------------------------------------------------
def load_pptx(path: str) -> str:
    try:
        prs = Presentation(path)
        texts = []

        for slide_idx, slide in enumerate(prs.slides):
            slide_texts = []

            for shape in slide.shapes:
                if shape.has_text_frame:
                    for p in shape.text_frame.paragraphs:
                        text = p.text.strip()
                        if text:
                            slide_texts.append(text)

            # 図・構成スライド救済（文字がほぼ無い場合）
            if not slide_texts and slide.shapes.title:
                title = slide.shapes.title.text.strip()
                if title:
                    slide_texts.append(f"{title}（図・構成スライド）")

            if slide_texts:
                texts.append(
                    f"\n# Slide {slide_idx + 1}\n" + "\n".join(slide_texts)
                )

        return "\n".join(texts)

    except Exception as e:
        print(f"[PPTX LOAD ERROR] {path}: {e}")
        return ""