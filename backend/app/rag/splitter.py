from langchain_text_splitters import RecursiveCharacterTextSplitter

from app.core.config import settings

text_splitter = RecursiveCharacterTextSplitter(
    chunk_size=settings.chunk_size,
    chunk_overlap=settings.chunk_overlap,
    length_function=len,
    keep_separator=True,
    add_start_index=True,
    strip_whitespace=True,
    separators=["\n\n", "\n", "。", "！", "？", "……", "，", ""],
)