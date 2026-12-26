# Grounded Answer Checker

A lightweight Python tool for checking whether an AI-generated answer is supported by a reference document.

Given a policy and an answer, the checker evaluates each sentence independently and returns a verdict with the relevant reference evidence.

Built using Python's standard library. No API keys, external models, or paid services required.

## Example

**Reference**

> Returns are free. Refunds take 7 days.

**AI answer**

> Returns are free. Refunds take 9 days. Customers earn points.

**Result**

| Claim | Verdict | Evidence |
|---|---|---|
| Returns are free. | `SUPPORTED` | Returns are free. |
| Refunds take 9 days. | `CONTRADICTED` | Refunds take 7 days. |
| Customers earn points. | `UNSUPPORTED` | None |

The checker also uses `UNCERTAIN` when a claim shares relevant keywords with the reference but the available rules cannot establish whether it is correct.

## Getting Started

### Requirements

- Python 3.9 or newer
- Git, if cloning the repository

### Setup

Clone the repository and open the project directory.

```bash
git clone https://github.com/TDSxJONEY/grounded-answer-checker.git
cd grounded-answer-checker
```

Create a virtual environment.

```bash
python -m venv .venv
```

Activate it in Windows CMD.

```cmd
.venv\Scripts\activate.bat
```

On macOS or Linux, use

```bash
source .venv/bin/activate
```

There are no third-party dependencies to install.

### Run the checker

The repository includes sample files for a quick run.

```bash
python checker.py --reference policy.txt --answer answer.txt
```

The CLI prints a JSON array containing the verdict and evidence for each claim.

```json
[
  {
    "claim": "Returns are free.",
    "verdict": "SUPPORTED",
    "evidence": "Returns are free."
  },
  {
    "claim": "Refunds take 9 days.",
    "verdict": "CONTRADICTED",
    "evidence": "Refunds take 7 days."
  }
]
```

To check your own documents, provide two UTF-8 text files.

```bash
python checker.py --reference my_policy.txt --answer ai_answer.txt
```

For available options

```bash
python checker.py --help
```

## How It Works

The checker uses a small set of deterministic rules. Each decision follows a fixed order so the same input produces the same result.

### System Architecture

```mermaid
flowchart TD
    A["Reference text file"] --> C["CLI"]
    B["AI answer text file"] --> C
    C --> D["check_answer()"]
    D --> E["Sentence splitting"]
    E --> F["check_claim()"]
    F --> G["Reference comparison"]
    G --> H["Verdict and evidence"]
    H --> I["JSON output"]
```

The CLI handles file input and output. The checking functions operate on strings, which also makes them usable directly from Python and easy to test.

### Claim Evaluation

```mermaid
flowchart TD
    A["Claim and reference"] --> B{"Exact normalized match?"}
    B -->|Yes| C["SUPPORTED"]
    B -->|No| D{"Fixed duration conflict?"}
    D -->|Yes| E["CONTRADICTED"]
    D -->|No| F{"Simple negation conflict?"}
    F -->|Yes| E
    F -->|No| G{"Keyword overlap?"}
    G -->|Yes| H["UNCERTAIN"]
    G -->|No| I["UNSUPPORTED"]
```

The rules run in the following order.

1. **Exact matching**  
   Normalize capitalization and whitespace, then compare the claim with each reference sentence.

2. **Numerical contradictions**  
   Detect different numbers in otherwise matching fixed-duration sentences, such as `Refunds take 7 days.` and `Refunds take 9 days.`

3. **Negation contradictions**  
   Detect simple changes involving `is not` or `are not`, such as `Returns are free.` and `Returns are not free.`

4. **Keyword overlap**  
   Remove common stop words and compare the remaining words. If some overlap exists, return `UNCERTAIN`.

5. **Unsupported claims**  
   If none of the rules match and there is no keyword overlap, return `UNSUPPORTED`.

### Verdicts

| Verdict | Meaning |
|---|---|
| `SUPPORTED` | The claim matches a reference sentence after normalization. |
| `CONTRADICTED` | A numerical or simple negation rule identifies a conflict. |
| `UNCERTAIN` | Some words overlap, but the checker cannot establish support. |
| `UNSUPPORTED` | The checker found no matching evidence or keyword overlap. |

For `UNCERTAIN`, the returned sentence is a candidate for review. It should not be treated as proof of the claim.

## Use as a Python Module

The checker can also be called directly.

```python
from checker import check_answer

reference = "Shipping is free. Refunds take 7 days."
answer = "Shipping is free. Refunds take 9 days."

for result in check_answer(reference, answer):
    print(result["verdict"], result["claim"])
```

Output

```text
SUPPORTED Shipping is free.
CONTRADICTED Refunds take 9 days.
```

Use `check_claim(reference, claim)` when evaluating a single claim.

## Project Structure

```text
grounded-answer-checker/
├── checker.py          # Checking rules and command-line interface
├── test_checker.py     # Automated tests
├── examples.json       # Example cases and expected verdicts
├── policy.txt          # Sample reference document
├── answer.txt          # Sample AI answer
├── .gitignore
└── README.md
```

## Tests

Run the test suite from the project directory.

```bash
python -m unittest -v
```

The tests cover

- Supported claims
- Unsupported claims
- Numerical contradictions
- Negation contradictions
- Uncertain claims
- Answers containing multiple claims
- Example cases loaded from `examples.json`

Example cases are checked using `unittest.subTest()`, so a failing case can be identified by its name.

## Design Decisions

**Keep the checking rules visible.**  
Each verdict can be traced to a specific rule. This makes it easier to investigate an unexpected result and explain how the checker reached its decision.

**Return evidence alongside the verdict.**  
A reviewer can inspect the reference sentence used for a decision. Unsupported claims have no evidence attached.

**Use only the standard library.**  
The project can run offline with Python installed. The checking logic is independent of any model provider.

## Limitations

The checker uses sentence-level rules and keyword matching. Its output is useful for identifying claims that need review, with several limitations worth knowing.

- **Paraphrases:** `Refunds take a week.` may be marked `UNCERTAIN` when the reference says `Refunds take 7 days.`
- **Shared vocabulary:** `Shipping is free.` and `Returns are free.` share a word even though they describe different policies. The checker may mark the claim `UNCERTAIN`.
- **Complex conditions:** Exceptions, comparisons, and multi-sentence reasoning are not fully understood.
- **Multiple facts in one sentence:** Sentence splitting does not separate every individual claim.
- **Numeric scope:** The numerical rule targets fixed durations. Statements such as `within 7 days` need additional reasoning about bounds.
- **Negation:** The current rule covers simple `is not` and `are not` constructions.

These rules can produce incorrect verdicts. A verdict should be reviewed against the reference when the answer affects a customer decision.

## What I Would Improve

The next improvement would be to evaluate semantic entailment on a labeled set of policy and answer pairs.

I would start with paraphrases, exceptions, and numerical bounds. Those cases would show where the current rules fail and provide a baseline for evaluating a local entailment model.

## Development

I used Codex as a coding guide while building the checker in small steps. I wrote the implementation in VS Code, reviewed the suggested rules, and ran the tests and CLI locally.

The project is intentionally small so the checking logic and its limitations can be inspected directly.