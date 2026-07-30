import pytest

from app.agent.knowledge_retriever import knowledge_retriever


@pytest.mark.parametrize(
    ("query", "expected_article_id"),
    [
        (
            "How can I request a refund?",
            "billing-refund",
        ),
        (
            "How do I reset my password?",
            "technical-password",
        ),
        (
            "When is the support team available?",
            
            "general-hours",
        ),
    ],
)
def test_retriever_finds_relevant_article(
    query: str,
    expected_article_id: str,
) -> None:
    results = knowledge_retriever.search(query)

    assert results
    assert results[0]["id"] == expected_article_id
    assert results[0]["score"] >= 0.1


def test_retriever_returns_empty_for_irrelevant_question() -> None:
    results = knowledge_retriever.search(
        "What is the weather on Mars?"
    )

    assert results == []