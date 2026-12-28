# saturation-assess scripts

Computes saturation against real codings. Invoked by the `saturation-assess` skill;
can also be run directly.

## Install

Requires [`uv`](https://docs.astral.sh/uv/), which provisions an isolated
environment per invocation — no global installs.

## Run

```bash
uv run --project skills/saturation-assess/scripts compute-saturation \
  --codings path/to/codings.csv \
  --codebook path/to/codebook.md \
  --rule guest_base_run_threshold \
  --group-by interview_id \
  --output-dir ./audit
```

`compute-saturation` is the console entry point declared in `pyproject.toml`;
invoking it this way resolves regardless of the current working directory. A bare
`compute_saturation.py` argument does **not** work — `uv run` treats a `.py`
argument as a filesystem path relative to the CWD, not to `--project`.

## What it computes, and what it refuses to

Two of the typed stopping rules in `STUDY-RECORD-CONTRACT.md` §8.4 are arithmetic:

| `--rule` | Computes |
|---|---|
| `guest_base_run_threshold` | Guest, Namey & Chen — **% new = new themes in the run ÷ unique themes in the base set**, evaluated over sliding windows after the base set. Parameters: `--base-size` (default 4), `--run-length` (default 2), `--threshold` (default 0.05). |
| `francis_initial_plus_stopping` | Francis et al. — an initial analysis sample followed by *k* consecutive units contributing nothing new. Parameters: `--initial-sample` (default 10), `--stopping-n` (default 3). |

Every other rule — `information_power`, `conceptual_depth`, `theoretical_saturation`,
`situated_interpretive_judgement`, `resource_constraint`, `hennink_range`,
`inclusion_criteria_satisfied`, `enriching_answer`, `other` — is a judgement.
Passing one returns `computed: false` with an explanation rather than a
manufactured number. That is deliberate: the point of typing the stopping rule is
that different rules commit you to different kinds of evidence, and inventing a
percentage for a rule that was never about percentages defeats it.

## Options

- `--codebook` — use the codebook's own entry list, its `type` (`flat` → a theme is
  an applied code; `scheme` → a theme is a `variable=value` pair, because a variable
  is always present and it is the *value* that is new), and its `aliases:` map.
  Without it, every non-reserved column is treated as a flat code and the payload
  says so.
- `--group-by` — **the column identifying the unit of *collection***, usually an
  interview id. Without it each CSV row is one unit, so a corpus segmented into
  meaning units will appear to saturate far too early. The payload always states
  which assumption was made.
- `--order-by` — sort by a column (a collection date, a sequence number). Default is
  CSV row order.
- `--output-dir` — also write a per-unit accumulation CSV.

## Output

JSON to stdout, which the skill turns into a report. Beyond the rule's own result it
carries the **accumulation table** (per unit: new themes, how many, running total),
the codes that were **never applied**, the **order assumption**, and any warnings.

Exit codes: `0` computed, `1` not computable from these data (too few units, an empty
base set), `2` a clean error (missing file, unknown column, unsupported
`schema_version`).

## Handling notes

- **Order is the whole computation.** If the CSV is not in collection order, every
  number is meaningless. The payload states the assumption in every run; it does not
  try to infer order.
- **Schema version.** Reads the codebook's `schema_version` and fails loudly (exit 2)
  if it is outside the supported set (currently `{1}`).
- **Missing code columns** are reported, never silently dropped — a codebook entry
  with no column in the codings is counted as never applied and named in the warnings.
- **Secondary codes** in a single `"primary, secondary"` cell split on the comma,
  per the shared CSV contract, and each becomes its own `variable=value` theme.
- **Zero themes in the base set** makes `% new` undefined; the program says so rather
  than dividing by zero or reporting 0%.

## Tests

```bash
uv run --group dev --project skills/saturation-assess/scripts pytest skills/saturation-assess/scripts/tests -q
```

33 tests over synthetic fixtures generated into pytest's `tmp_path`. They cover the
accumulation logic, both rules including their not-computable branches, the base-set
denominator, codebook parsing for `flat` and `scheme` (including that structural
sections such as `## Cross-checks` are not mistaken for variables), aliases, the
grouping fix for meaning-unit corpora, ordering, and the CLI's exit codes.

## Limitations

- A code recurring is **not** the same as a category acquiring properties. Charmaz's
  theoretical saturation is about conceptual depth, and reaching it quickly is a
  warning sign rather than a result. This program counts codes; it cannot see depth.
- Saturation is a claim about the unobserved. The number this program returns is
  evidence for a judgement, never a substitute for one — and under a reflexive frame
  the construct itself may be inappropriate.
- Only the two arithmetic rules are implemented. Adding another means adding a
  function and a `--rule` value; the accumulation table is rule-agnostic.
