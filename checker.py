#regular expression
import re
# phase 2
from typing import Literal, Optional, TypedDict

#building the cli
import argparse
import json
from pathlib import Path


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
    # numerical contradiction loop
    for sentence in sentences:
        if is_number_contradiction(sentence, claim):
            return {
                "claim": claim,
                "verdict": "CONTRADICTED",
                "evidence": sentence,
            }

    # integrate negation contradiction
    for sentence in sentences:
        if is_negation_contradiction(sentence, claim):
            return {
                "claim": claim,
                "verdict": "CONTRADICTED",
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


# improving keyword filtering
STOP_WORDS = {
    "a", "an", "the", "is", "are", "was",
    "were", "in", "on", "of", "to", "and"
}
# unsupported vs uncertain
def get_keywords(text: str) -> set[str]:
    """ improved return set of extract keywords"""
    words = set(re.findall(r"\b\w+\b", text.lower()))
    return words - STOP_WORDS

# detect numerical contradictions
def is_number_contradiction(reference: str, claim: str) -> bool:
    #extract numbers from both 
    ref_number = re.findall(r'\d+', reference)
    claim_number = re.findall(r'\d+', claim)

    pattern = r"[^0-9]+? (?:take|takes) \d+ days[.!]?"

    if not re.fullmatch(pattern, normalize(reference)):
        return False

    if not re.fullmatch(pattern, normalize(claim)):
        return False

    ref_normalized = re.sub(r"\d+", "number", normalize(reference))
    claim_normalized = re.sub(r"\d+", "number", normalize(claim))

    return ref_normalized == claim_normalized and ref_number != claim_number


#negation detection
def is_negation_contradiction(reference: str, claim: str) -> bool:
    ref_norm = normalize(reference)
    claim_norm = normalize(claim)
    # check for is not and are not

    pattern = r"\b(is|are) not\b"

    ref_negated = bool(re.search(pattern, ref_norm))
    claim_negated = bool(re.search(pattern, claim_norm))

    if ref_negated == claim_negated:
        return False

    ref_norm = re.sub(pattern, r"\1", ref_norm)
    claim_norm = re.sub(pattern, r"\1", claim_norm)

    return ref_norm == claim_norm

    # if "is not" in ref_norm:
    #     re.sub(r'\bnot\b\s*', '', ref_norm, flags=re.IGNORECASE)
    # if "is not" in claim_norm:
    #         re.sub(r'\bnot\b\s*', '', claim_norm, flags=re.IGNORECASE)
    # if "are not" in ref_norm:
    #         re.sub(r'\bnot\b\s*', '', ref_norm, flags=re.IGNORECASE)
    # if "are not" in claim_norm:
    #         re.sub(r'\bnot\b\s*', '', claim_norm, flags=re.IGNORECASE)

    # if ref_norm == claim_norm:
    #     return True
    

# we'll be creating check answer to check multiple claims at once
def check_answer(reference: str, answer: str) -> list[ClaimResult]:
    all_claims = split_claims(answer)
    results = [] # to store results 
    for claim in all_claims:
        results.append(check_claim(reference, claim))
    return results


def main():
    #argument parser
    parser = argparse.ArgumentParser(
        description="Check AI answers against a reference document."
    )
    # adding cli arguments
    parser.add_argument(
        "--reference",
        required=True,
        help="Path to the reference text file.",
    )
    parser.add_argument(
        "--answer",
        required=True,
        help="Path to the AI answer text file."
    )

    args = parser.parse_args()

    #read with try and catch block
    try:
        # reading the files
        reference = Path(args.reference).read_text(encoding="utf-8")
        answer = Path(args.answer).read_text(encoding="utf-8")
    except (OSError, UnicodeError) as error:
        parser.error(str(error))
        
    #running the checker
    results = check_answer(reference, answer)
    #printing the answer
    print(json.dumps(results, indent=2))



if __name__ == "__main__":
    # main block using cli
    main()
