"""Recreate the V1 calendar answers and check every candidate certificate."""

from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import sys

if sys.version_info < (3, 10):
    raise SystemExit("This replay requires Python 3.10 or newer.")

HERE = Path(__file__).resolve().parent
INPUTS = HERE.parent / "challenge"
sys.path[:0] = [str(HERE / "src/39"), str(HERE / "src/40/rivals")]
from checker import predict
from language import YES, NO, UNKNOWN, catalog, encode, parse, require
from readproof import verify
from rivals import METHODS, assess

# Original query and proof commitments, followed by a digest of the archived
# answer objects alone. Resource measurements are deliberately excluded.
QUERIES = "69aa11705dd126d92a49c736bf502d23577b9461d67298b854d28ea05d09cef5"
PROOFS = "7e729b4ba8ca689772ae0287932e50ec44d20cb709b25be57db10b10c4cf7181"
ANSWERS = "fcd7b1eabce4d13f40f5a15271dcef6b12c517efe91ba55524f8db6a2d6aebbf"
QUESTIONS = (("punctual", "safety"), ("punctual", "coverage"), ("punctual", "causal"),
             ("alternative", "coverage"), ("alternative", "causal"))
ORDER = ("candidate", "explicit", "dp", "punctual", "singleton", "pair", "lateness")


def digest(rows):
    return sha256(encode(rows) + b"\n").hexdigest()


def load_questions():
    clients = json.loads((INPUTS / "clients.json").read_bytes())
    archive = json.loads((INPUTS / "archive.json").read_bytes())
    require(len(clients) == 24 and clients.keys() == archive.keys(), "Client list changed")
    rows, expected = [], {}
    for name, c in clients.items():
        entry = archive[name]
        for (side, question), key, answer in zip(
                QUESTIONS, entry["queries"], entry["answers"], strict=True):
            case = dict(mode="calendar", jobs=c["jobs"], program=c["program"], allow=c["allow"],
                        question=question, reference=c["reference"], virtual=c[side])
            rows.append(dict(id=key, case=case))
            expected[key] = {"Y": YES, "N": NO}[answer]
    rows.sort(key=lambda r: r["id"])
    require(digest(rows) == QUERIES, "Query digest mismatch")
    return rows, expected


def run(data):
    result = {"candidate": predict(data)}
    for method in METHODS:
        case = parse(data)
        catalog(case)
        result[method] = {"status": assess(case, method)}
    return result


def main():
    queries, expected = load_questions()
    predictions, proofs = [], []
    for row in queries:
        key, data = row["id"], encode(row["case"])
        answers = run(data)
        predictions.append(dict(id=key, answers=answers))
        block = encode(answers["candidate"])
        definitive = answers["candidate"]["status"] in (YES, NO)
        checked = verify(data, block)
        require(definitive and checked, "Invalid certificate for " + key)
        proofs.append(dict(id=key, definitive=definitive, checked=checked,
                           sha256=sha256(block).hexdigest(), size=len(block)))
    require(digest(predictions) == ANSWERS, "Method answers differ from the V1 archive")
    require(digest(proofs) == PROOFS, "Proof digest mismatch")

    print("Method      Correct  False assurance  False refutation  Unresolved")
    for method in ORDER:
        counts = Counter()
        for row in predictions:
            actual = row["answers"][method]["status"]
            counts["correct" if actual == expected[row["id"]] else actual] += 1
        if method in ("candidate", "explicit", "dp"):
            require(counts["correct"] == len(queries), method + " disagrees with the answer key")
        print(f"{method:10}  {counts['correct']:7}  {counts[YES]:15}  "
              f"{counts[NO]:16}  {counts[UNKNOWN]:10}")

    print(f"\nMatched {len(queries)} query inputs and {len(predictions) * len(ORDER)} archived answers.")
    print(f"The proof reader accepted all {len(proofs)} candidate certificates.")
    print(f"Proof record SHA-256 {digest(proofs)}")


if __name__ == "__main__":
    main()
