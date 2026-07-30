import pytest

from app.agent.intent_classifier import intent_classifier
from app.models import SupportIntent


@pytest.mark.parametrize(
    ("message", "expected_intent"),
    [
        ("My card was charged twice", SupportIntent.BILLING),
        ("The login page shows an error", SupportIntent.TECHNICAL),
        (
            "Hello, can you tell me about your services?",
            SupportIntent.GENERAL,
        ),
        (
            "Please create a support ticket",
            SupportIntent.TICKET,
        ),
    ],
)
def test_intent_classifier(
    message: str,
    expected_intent: SupportIntent,
) -> None:
    result = intent_classifier.predict(message)

    assert result == expected_intent


def test_intent_classifier_rejects_empty_message() -> None:
    with pytest.raises(ValueError, match="Message cannot be empty"):
        intent_classifier.predict("   ")