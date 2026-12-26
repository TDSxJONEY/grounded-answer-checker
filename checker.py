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

def check_claim(reference: str, claim: str) -> ClaimResult:
    # split the reference
    splitted_sentences = split_claims(reference)
    for sentence in splitted_sentences:
        if normalize(sentence) == normalize(claim):
            return {"claim" : claim, "verdict": "SUPPORTED", "evidence": sentence}

    return {"claim": claim, "verdict": "UNCERTAIN", "evidence": None}


if __name__ == "__main__":
    reference = "Returns are free. Refunds take 7 days."
    print(check_claim(reference, "Shipping is free."))
    print(check_claim(reference, "Refunds take 7 days."))




