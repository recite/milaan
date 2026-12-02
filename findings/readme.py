"""Build Milaan's README table from the codebook, case judgments and measured pairs."""

import argparse
import csv
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent


def read_csv(path):
    """Read a CSV without coercing stored measurements or identifiers."""
    with path.open(newline="", encoding="utf-8") as stream:
        return list(csv.DictReader(stream))


def readme_section(rows, primary, rules):
    """Render the codebook with examples and counts from the measured pairs."""
    survey = [r for r in rows if r["cohort"] == "survey"]
    flagged = Counter(r["stage"] for r in survey)
    same_material = Counter(
        r["stage"]
        for r in survey
        if r["stage"] != "unresolved"
        and r["estimand"] == "same"
        and r["materiality"] == "material"
    )
    lines = [
        "For each pair of runs and reported quantity, assign one primary code "
        "at the first step shown to change the answer. The two count columns "
        f"cover {len(survey)} flagged pairs among {len(primary)} primary comparisons "
        f"in {len({p['id'] for p in primary})} sampled cases. The last column "
        "counts pairs with a diagnosed, material difference for the same intended "
        "quantity. Examples can also come from earlier benchmarks or replay checks.",
        "",
        "| Reason code | When to assign it | Measured example | Flagged | "
        "Same and material |",
        "|---|---|---|---:|---:|",
    ]
    if len({r["stage"] for r in rules}) != len(rules):
        raise ValueError("Duplicate stage in the reason codebook")
    for rule in rules:
        stage = rule["stage"]
        matches = [
            r
            for r in rows
            if r["cohort"] == rule["example_cohort"]
            and r["id"] == rule["example_id"]
            and r["stage"] == stage
        ]
        if len(matches) != 1:
            raise ValueError(f"Expected one labeled example for {stage}")
        row = matches[0]
        example = row["consequence"].replace("|", r"\|")
        lines.append(
            f"| `{stage}` | {rule['rule']} | {example} "
            f"[{row['id']}]({row['source']}) | {flagged[stage]} | "
            f"{same_material[stage]} |"
        )
    lines.extend(
        [
            "",
            "For each finding, the ledger records the intended quantity, "
            "who selected the consequential setting, "
            "and what changed on the measured input. An explicit missing-value policy "
            "and a silent software default can therefore share a reason code.",
            "",
            "Older specifications also carry short tags such as `DEFAULT` and "
            "`BUG`. The reason code locates the step where the results first diverge.",
            "",
            "[Reason codebook](findings/reason_codes.csv) · "
            "[Case-level judgments and evidence](findings/labels.csv) · "
            "[Measured pairs](survey500/results/pairs.csv) · "
            "[How to update](findings/README.md)",
        ]
    )
    return "\n".join(lines)


def generated_readme():
    """Replace the marked section after verifying each published survey label."""
    rules = read_csv(HERE / "reason_codes.csv")
    rows = read_csv(HERE / "labels.csv")
    pairs = read_csv(ROOT / "survey500/results/pairs.csv")
    primary = [p for p in pairs if p["role"] == "primary"]
    measured = {(p["id"], p["comparison"]) for p in primary if p["status"] != "agree"}
    survey = [r for r in rows if r["cohort"] == "survey"]
    labeled = {(r["id"], r["comparison"]) for r in survey}
    if measured != labeled or len(labeled) != len(survey):
        raise ValueError("Flagged primary comparisons must each have exactly one label")
    stages = {r["stage"] for r in rules}
    for r in rows:
        if r["stage"] not in stages:
            raise ValueError(f"Invalid stage for {r['id']}")
        if not (ROOT / r["source"].split("#")[0]).is_file():
            raise ValueError(f"Missing evidence for {r['id']}")
    text = (ROOT / "README.md").read_text()
    start = "<!-- reason-codes:start -->"
    end = "<!-- reason-codes:end -->"
    if (
        text.count(start) != 1
        or text.count(end) != 1
        or text.index(start) > text.index(end)
    ):
        raise ValueError("Expected one marked reason-code section")
    prefix, rest = text.split(start)
    _, suffix = rest.split(end)
    return f"{prefix}{start}\n{readme_section(rows, primary, rules)}\n{end}{suffix}"


def main():
    """Regenerate the README or fail if it differs from its checked-in sources."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    expected = generated_readme()
    readme = ROOT / "README.md"
    if args.check and expected != readme.read_text():
        parser.exit(1, "README is stale. Run python3 findings/readme.py.\n")
    if not args.check:
        readme.write_text(expected)


if __name__ == "__main__":
    main()
