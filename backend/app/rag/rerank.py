import requests

from app.core.config import settings


def cross_encoder_rerank(question: str,candidates,top_n: int = 4):
    texts = [doc.page_content for doc,_, in candidates]

    resp = requests.post(
        settings.rerank_api_url,
        headers={
            "Authorization": f"Bearer {settings.rerank_api_key}",
            "Content-Type": "application/json",
        },
        json={
            "model": settings.rerank_model,
            "query": question,
            "documents": texts,
            "top_n": min(top_n, len(texts)),
        },
        timeout=30
    )
    resp.raise_for_status()

    results = resp.json()["results"]
    return [(candidates[r["index"]][0],r["relevance_score"]) for r in results]