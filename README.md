# Universal Neuro-Symbolic Meta-Engine

**LLM perception + deterministic rule-engine decisions — for any business domain, with zero domain-specific code.**

This engine bridges the two flawed paradigms of decision automation:

* **Pure LLMs** understand messy human language but hallucinate, are non-deterministic, and can't produce legal audit trails.
* **Pure rule engines** are deterministic and auditable but blind to natural language.

Here, the LLM is used *strictly* as a perception layer (text → structured data), and a compiled **Zen Engine DMN** decision table is the *only* component allowed to make decisions — in microseconds, deterministically, with an audit reason for every outcome.

```
Messy Human Text ──► [Neural Perception] ──► [Resilience Layer] ──► [Symbolic Engine] ──► Audited Decision
(Email, Slack, PDF)    (LLM extraction)      (sanitize + validate)   (Zen DMN, ~µs)      (deterministic)
```

## Key Features

* **100% domain-agnostic ("meta-engine")** — drop in any JDM (JSON Decision Model) rules file; the engine *reverse-engineers the extraction schema from the rules themselves* via dynamic introspection. No new code for new domains.
* **Dynamic schema synthesis** — rule-cell FEEL expressions are analyzed to infer types, enums, non-negativity constraints, and even decompose computed inputs (`(monthly_debt * 12) / annual_income`) into atomic extractable fields, synthesized into runtime Pydantic models.
* **Resilience layer** — markdown/preamble stripping, strict numeric coercion (scientific notation, k/M suffixes, Unicode minus), NaN/Infinity rejection, injected-key elimination, and full schema validation between the probabilistic and deterministic layers.
* **Sub-millisecond symbolic execution** — compiled & cached Zen Engine decisions (~20–70µs observed) with explainable `audit_reason` outputs.
* **Two usage modes** — pure-JDM generalized mode, or a typed domain registry with hand-written Pydantic contracts and curated scenarios.
* **Adversarially hardened** — survives prompt injection, base64/transcript smuggling, linguistic negation, currency arithmetic, boundary values, and type-confusion attacks (see *Security Hardening*).

## Project Structure

```
├── main.py                     # CLI entrypoint (generalized mode)
├── pipeline.py                 # Python API: registry pipeline + backward-compatible expense API
├── app.py                      # Minimal OpenCode Go connectivity smoke test
├── core/
│   ├── engine.py               # NeuroSymbolicEngine — orchestrates the 3 layers
│   ├── introspector.py         # JDM -> dynamic Pydantic schema (type/enum/expression analysis)
│   ├── neural_extractor.py     # Schema-aware prompt builder + OpenCode Go LLM client
│   ├── resilience.py           # Sanitization, coercion, validation (the trust boundary)
│   ├── symbolic_engine.py      # Zen Engine compile/cache/evaluate
│   ├── registry.py             # DomainRegistry
│   └── models.py               # DomainSpec, GenericPipelineResult, base contracts
├── domains/                    # 5 registered domain packs (spec + models + rules.json)
│   ├── expense/  healthcare/  insurance/  finance/  ecommerce/
│   ├── expense_rules.json      # standalone JDMs for generalized mode
│   ├── loan_underwriting_rules.json
│   └── medical_triage_rules.json
├── examples/                   # 10 adversarial edge-case scenarios (injection, negation, boundaries)
├── tests/                      # Offline unit tests (introspector, resilience, security fixes)
├── test_suite.py               # Multi-domain suite (live) + --unittest (offline symbolic tests)
└── test_generalized_engine.py  # 3 domains through one engine, zero domain code
```

## Quick Start

```bash
# 1. Create a virtual environment and install dependencies
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# 2. Configure your OpenCode Go API key
cp .env.example .env
# edit .env -> OPENCODE_API_KEY=your_key_here
```

## Usage

### CLI — any text against any rules file

```bash
# Expense (default domain)
python main.py --text "Had dinner at Bistro Roma for $62.50 with receipt attached."

# Loan underwriting
python main.py --domain domains/loan_underwriting_rules.json \
  --text "Applicant earns $95k annual income, credit score is 740, debt-to-income ratio is 28%, zero bankruptcies."

# Medical triage
python main.py --domain domains/medical_triage_rules.json \
  --text "Patient is conscious, heart rate 145 bpm, SpO2 is 88%, severe chest pain."

# Pick a different model
python main.py --model kimi-k3 --text "..."
```

### Python API

```python
from core.engine import NeuroSymbolicEngine

engine = NeuroSymbolicEngine(default_model="kimi-k3")
result = engine.process(
    text="Submitting flight for $1,450. PDF receipt uploaded. No pre-approval.",
    rules="domains/expense_rules.json",   # any JDM artifact, or an in-memory dict
)
print(result.extracted_payload)   # structured, validated neural perception
print(result.symbolic_result)     # {'decision': 'MANAGER_REVIEW', 'audit_reason': ...}
```

```python
from pipeline import run_domain_pipeline

# Typed registry mode (hand-written Pydantic contracts per domain)
result = run_domain_pipeline(
    "Patient needs knee MRI after 8 weeks of physical therapy, referral attached.",
    domain_id="healthcare",
)
print(result.symbolic_result.decision, result.symbolic_result.copay_amount)
```

## Built-in Domains

| Domain | Mode | Example decision outputs |
|---|---|---|
| Corporate Expense Approvals | registry + generalized | `AUTO_APPROVED`, `MANAGER_REVIEW`, `REJECTED` |
| Healthcare Prior Authorization | registry | `AUTO_APPROVED`, `PEER_TO_PEER_REVIEW`, `DENIED` |
| Insurance Claims | registry | `AUTO_APPROVED_PAYOUT`, `FRAUD_INVESTIGATION`, `DENIED` |
| Mortgage Underwriting (computed DTI/LTV inputs) | registry + generalized | `AUTO_APPROVED` + rate, `MANUAL_UNDERWRITING`, `REJECTED` |
| E-Commerce Discount Pricing | registry | `DISCOUNT_APPLIED`, `PROMO_EXCLUDED`, `STANDARD_PRICING` |
| Loan Underwriting | generalized | `INSTANT_APPROVAL`, `MANUAL_UNDERWRITING`, `DECLINED` |
| ER Medical Triage | generalized | `LEVEL_1_RESUSCITATION` … `LEVEL_5_NON_URGENT` |

Adding a new domain = writing one JDM decision table. Nothing else.

## Testing

```bash
# Offline: all unit tests (introspector, resilience, security regressions)
python -m unittest discover tests

# Offline: symbolic DMN tests for all 5 domains
python test_suite.py --unittest

# Live (requires API key): 23-scenario multi-domain suite
python test_suite.py

# Live: generalized engine across 3 domains
python test_generalized_engine.py

# Live: 10 adversarial edge cases (injection, negation, currency math, boundaries)
python examples/run_all_examples.py
```

## Security Hardening

This engine was adversarially audited (100+ attack probes). Notable defenses:

* **Prompt injection** — resisted at 3 layers: LLM guidelines, injected-JSON-key elimination, and Zen ignoring output-spoofing payload keys.
* **Type confusion** — strict-parse-first numeric coercion; garbage strings (`"12abc34"`) are rejected, not synthesized into numbers; booleans can never become amounts.
* **Non-finite numbers** — NaN/Infinity are rejected before the symbolic layer (they crash Zen).
* **Negative-value exploits** — `ge=0` is inferred for non-negative domains, and DMN floor rows reject negative amounts/DTI/income/cart totals at the symbolic layer itself (defense in depth).
* **Computed inputs** — FEEL expression fields are decomposed into atomic variables so the neural layer extracts facts, and only Zen computes derived values.
* **Fail-safe bias** — malformed or ambiguous input degrades toward human review, never toward auto-approval.

## Tech Stack

* Python 3.9+, Pydantic v2 (dynamic model synthesis)
* [Zen Engine](https://gorules.com) (JDM/DMN decision tables, FEEL expressions)
* OpenAI-compatible client against the OpenCode Go endpoint (default model `kimi-k3`)
