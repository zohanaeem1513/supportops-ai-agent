import json
from pathlib import Path
from typing import TypedDict

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


class KnowledgeArticle(TypedDict):
    id: str
    category: str
    title: str
    content: str
    source: str


class RetrievalResult(KnowledgeArticle):
    score: float


class KnowledgeRetriever:
    def __init__(self, knowledge_path: str | Path) -> None:
        self._knowledge_path = Path(knowledge_path)
        self._articles: list[KnowledgeArticle] = json.loads(
            self._knowledge_path.read_text(encoding="utf-8")
        )

        documents = [
            (
                f"{article['category']} "
                f"{article['title']} "
                f"{article['content']}"
            )
            for article in self._articles
        ]

        self._vectorizer = TfidfVectorizer(
            lowercase=True,
            stop_words="english",
            ngram_range=(1, 2),
        )
        self._article_vectors = self._vectorizer.fit_transform(
            documents
        )

    def search(
        self,
        query: str,
        category: str | None = None,
        top_k: int = 1,
        minimum_score: float = 0.1,
    ) -> list[RetrievalResult]:
        if not query.strip():
            return []

        query_vector = self._vectorizer.transform([query])
        scores = cosine_similarity(
            query_vector,
            self._article_vectors,
        )[0]

        ranked_indices = scores.argsort()[::-1]
        results: list[RetrievalResult] = []

        for index in ranked_indices:
            article = self._articles[index]

            if (
                category is not None
                and article["category"] != category
            ):
                continue

            score = float(scores[index])

            if score < minimum_score:
                continue

            results.append(
                {
                    **article,
                    "score": score,
                }
            )

            if len(results) == top_k:
                break

        return results


KNOWLEDGE_PATH = (
    Path(__file__).resolve().parents[1]
    / "data"
    / "knowledge_base.json"
)

knowledge_retriever = KnowledgeRetriever(KNOWLEDGE_PATH)