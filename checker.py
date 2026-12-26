#regular expression
import re
# phase 2
from typing import Literal, Optional, TypedDict

#defining verdict types
Verdict = Literal["SUPPORTED", "UNSUPPORTED", "CONTRADICTED", "UNCERTAIN"]

#Definig result structure
class ClaimResult(TypedDict):
    claim : str
    verdict: Verdict
    evidence: Optional[str]

#normalization function
def normalize(text: str) -> str:
    """Capitalization and whitespace"""
    return " ".join(text.lower().split())

def split_claims(answer: str) -> list[str]:
    """Split an answer into sentences for claim checking."""
    return [
        sentence.strip()
        for sentence in re.split(r"(?<=[.!?])\s+", answer.strip())
        if sentence.strip()
    ]

# check claim
#upadating this now
def check_claim(reference: str, claim: str) -> ClaimResult:
    sentences = split_claims(reference)

    # check exact matches first
    for sentence in sentences:
        if normalize(sentence) == normalize(claim):
            return {
                "claim": claim,
                "verdict": "SUPPORTED",
                "evidence": sentence,
            }

    #check for keyword overlap
    claim_keywords = get_keywords(claim)

    for sentence in sentences:
        sentence_keywords = get_keywords(sentence)
        common_words = sentence_keywords & claim_keywords

        if common_words:
            return {
                "claim": claim,
                "verdict": "UNCERTAIN",
                "evidence": sentence,
            }
    # No sentence shared any keywords
    return {"claim": claim, "verdict": "UNSUPPORTED", "evidence": None}



# unsupported vs uncertain
def get_keywords(text: str) -> set[str]:
    """return set of extract keywords"""
    return set(re.findall(r"\b\w+\b", text.lower()))


if __name__ == "__main__":
    reference = "Returns are free. Refunds take 7 days."
    print(check_claim(reference, "Refunds take 7 days."))
    print(check_claim(reference, "Customers earn loyalty points."))
    print(check_claim(reference, "Refunds take a week."))





