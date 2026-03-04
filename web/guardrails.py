"""
Guardrails module for chat features.

Provides a lightweight pre-screen that detects investment-decision questions
(e.g. "should I invest?", "is this a good deal?", "which company is better?")
and returns a refusal message instead of forwarding to the main LLM.
"""

import anthropic


GUARDRAIL_MODEL = "claude-haiku-4-5-20251001"

CLASSIFIER_PROMPT = """\
You are a classifier. Your job is to determine whether a user message is asking \
for an investment decision, recommendation, or subjective judgment about whether \
to invest, whether a deal is good or bad, or whether one company/deal is better \
than another.

FLAG the message (respond "YES") if the user is asking:
- Whether they should invest in a company
- Whether a deal/company is good, bad, worth it, attractive, or promising
- To rank, rate, or score companies or deals
- Which company or deal is better, stronger, or preferable
- For a recommendation on what to do (invest, pass, pursue, etc.)
- For the assistant's opinion on the investment merit of a company

Do NOT flag (respond "NO") if the user is asking:
- Factual questions about a company (revenue, team, market size, risks, etc.)
- For side-by-side factual comparisons without asking for a judgment
- To summarize or explain information from the memo
- About specific data points, metrics, or claims in the documents
- General questions about the industry or market

Respond with ONLY "YES" or "NO". Nothing else."""

REFUSAL_MESSAGE = (
    "Woodsy is designed to help you synthesize diligence materials and explore "
    "the data — but it can't make investment decisions for you. I'm not able to "
    "tell you whether to invest, whether a deal is good or bad, or which company "
    "is the better opportunity.\n\n"
    "What I *can* help with: surfacing specific facts, comparing data points "
    "side-by-side, identifying risks or discrepancies in the source documents, "
    "and answering factual questions about the memos. Want to try rephrasing "
    "your question?"
)


def check_guardrail(user_message: str) -> str | None:
    """
    Pre-screen a user message for investment-decision questions.

    Returns the refusal message string if the message is flagged,
    or None if it passes.
    """
    client = anthropic.Anthropic()

    response = client.messages.create(
        model=GUARDRAIL_MODEL,
        max_tokens=4,
        temperature=0.0,
        system=CLASSIFIER_PROMPT,
        messages=[{"role": "user", "content": user_message}],
    )

    answer = response.content[0].text.strip().upper()
    if answer == "YES":
        return REFUSAL_MESSAGE
    return None
