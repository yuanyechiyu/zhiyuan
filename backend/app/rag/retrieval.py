from app.rag.query_rewriter import rewrite_query
from app.rag.rerank import cross_encoder_rerank
from app.rag.vector_store import search

def search_fast(query: str, k: int = 4, filter=None):
    return search(query, k=k, filter=filter)

def search_balanced(query: str, k: int = 4, filter=None, n_rewrites: int = 3):
    queries = [query] + rewrite_query(query, n=n_rewrites)
    best = {}
    for q in queries:
        for doc, score in search(q, k=k, filter=filter):
            key = doc.page_content
            if key not in best or score < best[key][1]:
                best[key] = (doc, score)
    ranked = sorted(best.values(), key=lambda item: item[1])
    return ranked[:k]

def search_extreme(query: str, k: int = 4, filter=None, candidates_k: int = 20, n_rewrites: int = 3):
    queries = [query] + rewrite_query(query, n=n_rewrites)

    candidate_map = {}
    for q in queries:
        for doc,score in search(q, k=candidates_k, filter=filter):
            key = doc.page_content
            if key not in candidate_map or score < candidate_map[key][1]:
                candidate_map[key] = (doc, score)

    candidates = list(candidate_map.values())

    return cross_encoder_rerank(query, candidates, top_n=k)
