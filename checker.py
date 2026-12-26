import re
#regular expression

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
    claims = split_claims(answer)

print(claims)


