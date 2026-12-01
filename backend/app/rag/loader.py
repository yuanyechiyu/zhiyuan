from pathlib import Path
from urllib.parse import urlparse

from docx import Document as DocxDocument
from langchain_community.document_loaders import TextLoader, CSVLoader, PyPDFLoader
from langchain_core.documents import Document


def _load_docx(path: str) -> list[Document]:
    """使用 python-docx 提取段落与表格，避免 unstructured 的额外运行时依赖。"""
    doc = DocxDocument(path)
    parts = [p.text.strip() for p in doc.paragraphs if p.text.strip()]
    for table in doc.tables:
        for row in table.rows:
            cells = [cell.text.strip() for cell in row.cells]
            if any(cells):
                parts.append(" | ".join(cells))
    text = "\n".join(parts).strip()
    if not text:
        raise ValueError("文档解析后无有效内容")
    return [Document(page_content=text, metadata={"source": path})]


def load(path: str):
    file_type = Path(urlparse(path).path).suffix.lstrip(".").lower()
    if file_type == "txt":
        loader = TextLoader(file_path=path, encoding="utf-8")
    elif file_type == "csv":
        loader = CSVLoader(file_path=path, encoding="utf-8")
    elif file_type == "pdf":
        loader = PyPDFLoader(file_path=path, extraction_mode="plain")
    elif file_type == "docx":
        return _load_docx(path)
    elif file_type == "doc":
        # 旧版 .doc 为二进制格式，需借助 LibreOffice 转换；这里兼容实际是 docx 的文件
        try:
            return _load_docx(path)
        except Exception as exc:
            raise ValueError(
                "暂不支持旧版 .doc 格式，请用 Word 将文件另存为 .docx 后重新上传"
            ) from exc
    elif file_type in ("md", "markdown"):
        loader = TextLoader(file_path=path, encoding="utf-8")
    else:
        raise ValueError(f"不支持的文件类型：{file_type}")
    return loader.load()
