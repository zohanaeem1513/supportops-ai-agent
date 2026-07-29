from app.models import SupportIntent


BILLING_KEYWORDS = (
    "billing",
    "payment",
    "invoice",
    "refund",
    "charged",
    "billed",
)

TECHNICAL_KEYWORDS = (
    "error",
    "login",
    "password",
    "bug",
    "crash",
)


def detect_intent(message: str) -> SupportIntent:
    normalized_message = message.lower()

    if any(keyword in normalized_message for keyword in BILLING_KEYWORDS):
        return SupportIntent.BILLING

    if any(keyword in normalized_message for keyword in TECHNICAL_KEYWORDS):
        return SupportIntent.TECHNICAL

    return SupportIntent.GENERAL


