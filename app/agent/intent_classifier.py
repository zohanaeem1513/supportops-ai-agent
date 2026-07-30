from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline

from app.models import SupportIntent


TRAINING_DATA: list[tuple[str, str]] = [
    # Billing examples
    ("I was charged twice", "billing"),
    ("I need a refund", "billing"),
    ("My payment failed", "billing"),
    ("Where can I download my invoice?", "billing"),
    ("How do I cancel my subscription?", "billing"),
    ("My credit card was declined", "billing"),

    # Technical examples
    ("The application keeps crashing", "technical"),
    ("I cannot log in to my account", "technical"),
    ("I am getting a server error", "technical"),
    ("The website is not loading", "technical"),
    ("My password reset link does not work", "technical"),
    ("The API connection is failing", "technical"),

    # General examples
    ("What services do you provide?", "general"),
    ("How can I contact your team?", "general"),
    ("What are your business hours?", "general"),
    ("Tell me more about your company", "general"),
    ("Do you offer customer support?", "general"),
    ("Where is your office located?", "general"),
    ("Hello", "general"),
    ("Hi SupportOps", "general"),
    ("Hello, I need some information", "general"),
    ("Good morning", "general"),




        # Ticket examples
    ("Create a support ticket", "ticket"),
    ("I want to open a ticket", "ticket"),
    ("Please raise a ticket for this issue", "ticket"),
    ("I need to report a problem", "ticket"),
    ("Escalate my issue to the support team", "ticket"),
    ("Connect me with a human support agent", "ticket"),
]





class LocalIntentClassifier:
    def __init__(self) -> None:
        messages = [message for message, _ in TRAINING_DATA]
        labels = [label for _, label in TRAINING_DATA]

        self.model = Pipeline(
            [
                ("vectorizer", TfidfVectorizer(ngram_range=(1, 2))),
                (
                    "classifier",
                    LogisticRegression(
    max_iter=1000,
    random_state=42,
    class_weight="balanced",
),
                ),
            ]
        )

        self.model.fit(messages, labels)

    def predict(self, message: str) -> SupportIntent:
        if not message.strip():
            raise ValueError("Message cannot be empty")

        predicted_label = str(self.model.predict([message])[0])
        return SupportIntent(predicted_label)


intent_classifier = LocalIntentClassifier()