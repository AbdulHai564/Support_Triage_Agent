from loguru import logger
from pydantic import ValidationError

from app.llm import llm
from app.schema import Classification

classifier = llm.with_structured_output(Classification)

SYSTEM = """You classify support emails for a SaaS project-management app.
Pick exactly ONE category and ONE urgency from the allowed values.

Categories:
- billing: charges, invoices, payment methods, duplicate charges, plan prices
- refund: the customer explicitly asks for money back or a refund
- subscription: upgrade, downgrade, cancel, free trial
- technical: bugs, errors, API, integrations, performance
- account: login, password, 2FA, team members, deleting an account
- products: questions about features or how the product works
- general: anything unclear or not covered above
- spam: ads, scams, irrelevant messages

confidence is how sure you are, from 0 to 1.
If the email is about something we don't clearly support, or you are
unsure, choose "general" and give a LOW confidence.
reason is one short sentence explaining your choice.

Urgency:
- urgent: money lost or at risk, can't use the product at all, security issues
- high: a paid feature is broken, time-sensitive billing problems
- medium: how-to questions, non-blocking bugs
- low: feature requests, general feedback, spam"""


def classification(subject, body):
    email_text = f"Subject: {subject}\n\n{body}"
    message = [
        ("system", SYSTEM),
        ("human", email_text),
    ]

    for attempt in range(2):
        try:
            return classifier.invoke(message)
        except ValidationError as e:
            logger.warning("ValidationError on attempt {}/2", attempt + 1)
            message.append(
                (
                    "human",
                    f"Your last attempt was invalid:\n{e}\n"
                    "Please use only the allowed values for category and urgency, "
                    "and make sure confidence is between 0 and 1.",
                )
            )
        except Exception:
            logger.exception("API ISSUE")
            break

    logger.error("falling back to default")
    return Classification(
        category="general",
        urgency="medium",
        confidence=0.0,
        reason="classification failed and needs a human review",
    )


if __name__ == "__main__":
    print(classification("Charged twice", "I was charged twice for Pro, please refund one"))
    print(classification("SSO", "Can you add SAML single sign-on for our 200 employees?"))
