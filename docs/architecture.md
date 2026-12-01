# Public system architecture

The public implementation processes one already paired clearance and readback at a time. The caller supplies the order and role of the two inputs. Each comparison is independent of earlier exchanges.

| Component | Responsibility |
| --- | --- |
| `optimus/verification.py` | Normalize transcripts, parse complete clauses, compare canonical field values, and return structured evidence. |
| `optimus/__main__.py` | Provide the single-exchange and synthetic replay commands and serialize results as JSON. |
| `examples/exchanges.json` | Store the authored synthetic transcripts and expected outcomes used by the replay. |
| `optimus/demo.py` | Run the bundled scenarios through the same verifier and render an offline HTML report. |
| `tests/` | Verify normalization, comparison, refusals to classify out-of-scope inputs, and the CLI and report paths. |

## Data flow

1. The caller passes two nonblank strings to `verify_readback(controller, pilot)`.
2. Each transcript is split into clauses. The parser canonicalizes supported digit words and instruction variants, then extracts fields by matching complete clauses.
3. The verifier compares controller and pilot fields. It returns a status with per-field outcomes, or parse issues if the pair could not be compared.
4. The CLI serializes the result as JSON. In replay mode it can also render the same results into a static report.

The verifier stores no transcript history and performs no network requests. The CLI accepts text, writes results to standard output, and writes one local HTML file when the caller requests a report.
