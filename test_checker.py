#writing the automated tests
import unittest
from checker import check_claim, check_answer

class TestChecker(unittest.TestCase):
    def test_supported(self):
        reference = "Returns are free."
        claim = "Returns are free."

        result = check_claim(reference, claim)

        self.assertEqual(result["verdict"], "SUPPORTED")

    def test_unsupported(self):
        reference = "Returns are free."
        claim = "Customer earn points."

        result = check_claim(reference, claim)

        self.assertEqual(result["verdict"], "UNSUPPORTED")

    def test_number_contradiction(self):
        ref = "Refunds take 7 days."
        claim = "Refunds take 9 days."
        res = check_claim(ref,claim)
        self.assertEqual(res["verdict"], "CONTRADICTED")

    def test_negation_contradiction(self):
            ref = "Returns are free."
            claim = "Returns are not free."
            res = check_claim(ref,claim)
            self.assertEqual(res["verdict"], "CONTRADICTED")

    def test_uncertain(self):
                ref = "Refunds take 7 days."
                claim = "Refunds take a week."
                res = check_claim(ref,claim)
                self.assertEqual(res["verdict"], "UNCERTAIN")

    def test_mixed_answer(self):
        reference = "Returns are free. Refunds take 7 days."
        answer = "Returns are free. Refunds take 9 days. Customers earn points."

        results = check_answer(reference, answer)
        verdicts = [result["verdict"] for result in results]

        self.assertEqual(
            verdicts,
            ["SUPPORTED", "CONTRADICTED", "UNSUPPORTED"],
        )

    #json.example wala

    def test_example_cases(self):
        import json 

        with open("examples.json", encoding="utf-8") as file:
            examples = json.load(file)

        for example in examples:
            with self.subTest(name=example["name"]):
                results = check_answer(
                    example["reference"],
                    example["answer"],
                )

                verdicts = [result["verdict"] for result in results]
                self.assertEqual(verdicts, example["expected"])
          


    '''| Test name | Reference | Claim | Expected |
|---|---|---|---|
| `test_unsupported` | Returns are free. | Customers earn points. | `UNSUPPORTED` |
| `test_number_contradiction` | Refunds take 7 days. | Refunds take 9 days. | `CONTRADICTED` |
| `test_negation_contradiction` | Returns are free. | Returns are not free. | `CONTRADICTED` |
| `test_uncertain` | Refunds take 7 days. | Refunds take a week. | `UNCERTAIN` |'''


if __name__ == "__main__":
    unittest.main()