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

#manual testing

if __name__ == "__main__":
    answer = "Returns are free. Refunds take 7 days. Shipping is free."
    #claims = split_claims(answer)
    an = normalize(" Returns are ACCEPTED    ")
    print(an)




