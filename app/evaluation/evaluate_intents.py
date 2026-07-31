import json
from pathlib import Path

from sklearn.metrics import accuracy_score, classification_report

from app.agent.intent_classifier import intent_classifier


DATASET_PATH = Path(__file__).with_name(
    "intent_dataset.json"
)

INTENT_LABELS = [
    "billing",
    "technical",
    "ticket",
    "general",
]


def load_dataset() -> list[dict[str, str]]:
    with DATASET_PATH.open(encoding="utf-8") as file:
        return json.load(file)


def evaluate_classifier() -> None:
    dataset = load_dataset()

    expected_intents = [
        example["expected_intent"]
        for example in dataset
    ]

    predicted_intents = [
        intent_classifier.predict(
            example["message"]
        ).value
        for example in dataset
    ]

    accuracy = accuracy_score(
        expected_intents,
        predicted_intents,
    )

    print(f"Evaluation examples: {len(dataset)}")
    print(f"Accuracy: {accuracy:.2%}")
    print()
    print("Classification report:")
    print(
        classification_report(
            expected_intents,
            predicted_intents,
            labels=INTENT_LABELS,
            zero_division=0,
        )
    )

    incorrect_predictions = [
        (
            example["message"],
            expected,
            predicted,
        )
        for example, expected, predicted in zip(
            dataset,
            expected_intents,
            predicted_intents,
        )
        if expected != predicted
    ]

    if incorrect_predictions:
        print("Incorrect predictions:")

        for message, expected, predicted in incorrect_predictions:
            print(f"- Message: {message}")
            print(f"  Expected: {expected}")
            print(f"  Predicted: {predicted}")
    else:
        print("All predictions were correct.")


if __name__ == "__main__":
    evaluate_classifier()