from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from dataclasses import dataclass
from app.models import SupportIntent


TRAINING_DATA: list[tuple[str, str]] = [
    # Billing examples
    ("I was charged twice", "billing"),
    ("I need a refund", "billing"),
    ("My payment failed", "billing"),
    ("Where can I download my invoice?", "billing"),
    ("How do I cancel my subscription?", "billing"),
    ("My credit card was declined", "billing"),
    ("Why did my subscription renew?", "billing"),
    ("I was billed after cancelling my plan", "billing"),
    ("There is an unexpected recurring payment", "billing"),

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
@dataclass(frozen=True)
class IntentPrediction:
    intent: SupportIntent
    confidence: float
    is_out_of_domain: bool




class LocalIntentClassifier:
    def __init__(self) -> None:
        messages = [message for message, _ in TRAINING_DATA]
        labels = [label for _, label in TRAINING_DATA]

        self.model = Pipeline(
            [
                ("tfidf", TfidfVectorizer()),
                (
    "classifier",
    LogisticRegression(
        max_iter=1000,
        class_weight="balanced",
    ),
),
            ]
        )

        self.model.fit(messages, labels)

    def predict_with_confidence(
        self,
        message: str,
    ) -> IntentPrediction:
        if not message.strip():
            raise ValueError("Message cannot be empty")
        vectorizer = self.model.named_steps["tfidf"]
        feature_vector = vectorizer.transform([message])

        is_out_of_domain = feature_vector.nnz == 0

        probabilities = self.model.predict_proba([message])[0]
        highest_probability_index = int(probabilities.argmax())

        predicted_label = str(
            self.model.classes_[highest_probability_index]
        )
        confidence = float(
            probabilities[highest_probability_index]
        )

        return IntentPrediction(
          intent=SupportIntent(predicted_label),
          confidence=confidence,
          is_out_of_domain=is_out_of_domain,
)

    def predict(self, message: str) -> SupportIntent:
        prediction = self.predict_with_confidence(message)
        return prediction.intent


intent_classifier = LocalIntentClassifier()
    