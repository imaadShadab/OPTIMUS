# OPTIMUS — AI-Powered Aviation Communication Integrity Monitoring

**Ongoing Independent Research | Preliminary Experimental Evaluation**

OPTIMUS investigates how computational methods can help identify discrepancies between air traffic control (ATC) clearances and pilot readbacks. This repository provides a reproducible, text-only demonstration of that task. It accepts an already paired controller clearance and pilot reply, compares supported fields, and reports matches, discrepancies, omissions, or unsupported input. The public verifier uses deterministic rules. The broader research investigates machine learning for the same task.

## Background and research problem

OPTIMUS began as a team prototype at the NavX Academia Hackathon organized by Dubai Air Navigation Services (dans). The project has continued as independent research on automatic readback discrepancy detection.

Readback gives controllers and pilots an opportunity to detect a misheard or misstated clearance. A readback can contain the same numbers in spoken form, omit a clearance field, or substitute a different value or direction. The public prototype tests whether a verifier can distinguish these cases and explain its decision field by field when given a pre-paired exchange in a specified transcript grammar. [FAA Aeronautical Information Manual, §4-4-7](https://www.faa.gov/air_traffic/publications/atpubs/aim_html/chap4_section_4.html)

## Objectives

- Normalize digit words and written numbers into comparable representations.
- Compare flight levels, headings, runway designators, and selected associated instructions.
- Report which field matched, differed, was missing, or was unexpected.
- Return an unsupported outcome when the grammar cannot determine what either side said.
- Make the public demonstration reproducible offline with synthetic inputs and automated tests.

## Architecture and methodology

```mermaid
flowchart LR
    A["Controller clearance"] --> N["Normalize and parse each transcript"]
    B["Pilot readback"] --> N
    N -->|Parsed fields| C["Compare field values"]
    N -->|Unrecognized or repeated field| U["Unsupported with parse evidence"]
    C --> D["Assign status and retain field checks"]
    U --> O["JSON output or synthetic HTML report"]
    D --> O
```

The parser consumes complete clauses and extracts named fields from each side independently. The comparison checks each controller field against the pilot fields. A mismatch indicates that both transcripts supplied the field with different normalized values. An incomplete result identifies a missing field. A verified result means all fields in this grammar matched for the supplied pair. See the [architecture](docs/architecture.md) and [public methodology](docs/methodology.md) for the grammar, outcomes, and decision order.

## Installation

Use Python 3.11 or later. The repository uses the Python standard library and runs directly from a checkout. Once the repository is available on GitHub, clone it and check the command line entry point.

```text
git clone https://github.com/imaadShadab/OPTIMUS.git
cd OPTIMUS
python --version
python -m optimus --help
```

If you already have a local checkout, start at its repository root. On systems where Python is invoked as `python3`, substitute `python3` for `python`.

## Usage

For a quick start in a Python editor, open `optimus/__main__.py` and run that file. With no arguments it prints the nine synthetic results as JSON. You can also run `python optimus/__main__.py` from the repository root. The other files in `optimus/` provide code used by this entry point.

Compare one pre-paired exchange. The JSON includes the normalized values and the outcome for each field.

```text
python -m optimus check --controller "Turn right heading 135" --pilot "Left heading one three five"
```

```json
{
  "status": "discrepancy",
  "checks": [
    {"field": "heading", "expected": "135", "received": "135", "outcome": "match"},
    {"field": "turn", "expected": "right", "received": "left", "outcome": "mismatch"}
  ],
  "issues": []
}
```

Replay the [synthetic exchanges](examples/exchanges.json), generate an optional browser report, and run the tests.

```text
python -m optimus demo
python -m optimus demo --html optimus-demo.html
python -m unittest discover -s tests -v
```

Open `optimus-demo.html` in a browser. The report presents the input transcripts, observed outcomes, and field-level evidence for each synthetic exchange.

## Preliminary evaluation

Public evidence consists of functional verification on nine authored synthetic scenarios. All nine produced their expected status in the documented replay. The suite covers matching readbacks, changed values or directions, omitted fields, acknowledgment-only replies, and text outside the grammar.

| Observed status | Synthetic scenarios |
| --- | ---: |
| Verified | 2 |
| Discrepancy | 4 |
| Incomplete | 2 |
| Unsupported | 1 |

The scenarios were designed to exercise specific code paths and are available alongside their expected outcomes. They provide no estimate of accuracy, false-alert rate, or generalization on operational data.

## Limitations and future research

The demonstration assumes correctly paired, clean English text in a restricted grammar with call signs and facility identifiers already removed. It supports a small subset of clearance elements and cannot resolve multi-turn context, speech recognition errors, overlapping transmissions, or speaker identity. A matching pair may still be unsafe or incorrect in context.

Future research includes comparing lightweight learned methods with deterministic baselines, studying robustness to transcription errors and unseen phraseology, and evaluating when a system should defer an uncertain decision. Independent test data with documented provenance would support those evaluations.

## Research status and acknowledgements

The original browser prototype was developed collaboratively by the OPTIMUS hackathon team. The independent research is continued by the repository maintainer, `imaadShadab`. This repository documents the standalone demonstration and credits the team for the original prototype. The project acknowledges Dubai Air Navigation Services for organizing the NavX Academia Hackathon. Software citation metadata is available in [CITATION.cff](CITATION.cff).

## Academic and operational disclaimer

OPTIMUS is an experimental research prototype for academic study and demonstration. It is not certified or intended for operational air traffic control, flight operations, or safety-critical decision-making.
