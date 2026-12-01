# Public demonstration methodology

## Task and supported input

The unit of analysis is one controller clearance and its already paired pilot readback. Supply one supported clause or separate distinct clauses with semicolons. Strip call signs, station identifiers, and unrelated dialogue before comparison. Clause order is ignored after fields are extracted. The grammar allows case and spacing variation and a trailing period on a clause.

| Family | Example input | Canonical fields |
| --- | --- | --- |
| Flight level | `Climb and maintain flight level two five zero` or `Climbing to FL250` | `flight_level` as three digits and optional `vertical_instruction` of `climb`, `descend`, or `maintain`. |
| Heading | `Turn right heading zero niner zero` or `Right heading 090` | `heading` from `001` through `360` and optional `turn` of `left` or `right`. A bare heading or `fly heading` is also accepted. |
| Runway | `Runway 08 left, cleared to land` or `Runway 08L cleared to land` | `runway` from `01` through `36`, optional `runway_side` (`l`, `r`, `c`), and one optional `runway_instruction` (`land`, `takeoff`, `line_up_and_wait`). Put the instruction after the runway designator. |

Number values use written digits or individual spoken digits such as `zero niner zero`. The grammar also recognizes `tree`, `fower`, and `fife`. A pilot reply consisting solely of `Roger` or `Wilco` supplies no comparison fields. Other forms follow the clause grammar above. The grammar is scoped to this demonstration.

## Decision rules

An unrecognized clause or repeated field makes the pair `unsupported` and returns side-specific parse evidence. Empty input is an argument error. For a fully parsed pair, the verifier checks every expected field and also reports any pilot-only fields.

| Status | Meaning, in priority order for parsed pairs |
| --- | --- |
| `discrepancy` | At least one field has different controller and pilot values. |
| `unsupported` | There is a pilot-only field, with no explicit mismatch. |
| `incomplete` | At least one expected field is missing, with no explicit mismatch or pilot-only field. |
| `verified` | The pilot supplied the same set of fields and values as the controller. |

The `check` command exits with code 0 for a completed comparison of any status and code 2 for invalid arguments. The `demo` command exits with code 1 if a fixture has an unexpected status.

## Verification protocol

The [fixture file](../examples/exchanges.json) contains newly authored synthetic exchanges selected for coverage of specific rule paths. Each fixture declares the expected overall status. The replay runs all fixtures through the public verifier. The automated tests also assert normalized values, individual field outcomes, parse failures, and CLI output. These checks measure agreement with authored expectations on the included inputs. Generalization and error rates require independent evaluation data.
