"""
main.py
CLI Entrypoint for the Universal Neuro-Symbolic Meta-Engine.

Usage:
    # Run default expense test suite:
    python main.py

    # Run custom text on default expense domain:
    python main.py --text "Had dinner at Bistro Roma for $62.50 with receipt attached."

    # Run custom text on Loan Underwriting domain:
    python main.py --domain domains/loan_underwriting_rules.json --text "Applicant earns $95k annual income, credit score is 740, debt-to-income ratio is 28%, zero bankruptcies."

    # Run custom text on Medical Triage domain:
    python main.py --domain domains/medical_triage_rules.json --text "Patient is conscious, heart rate 145 bpm, SpO2 is 88%, severe chest pain."
"""

import argparse
import sys
from pathlib import Path
from typing import Any, Dict

from core.engine import GenericExecutionResult, NeuroSymbolicEngine
from test_suite import run_interactive_suite


def display_generic_result(res: GenericExecutionResult):
    """Renders a formatted terminal report for any domain execution."""
    border = "═" * 78
    divider = "─" * 78

    print(f"\n╔{border}╗")
    print(f"║ {f'UNIVERSAL NEURO-SYMBOLIC EXECUTION [{res.domain_name}]':^76} ║")
    print(f"╠{border}╣")
    print(f"║ 📥 INPUT UNSTRUCTURED TEXT:                                                ║")
    input_lines = [res.raw_input_text[i:i+70] for i in range(0, len(res.raw_input_text), 70)]
    for line in input_lines:
        print(f"║    \"{line:<70}\" ║")
    print(f"╟{divider}╢")
    print(f"║ 🧠 NEURAL PERCEPTION (OpenCode Go LLM -> Dynamic Schema)                    ║")
    for k, v in res.extracted_payload.items():
        val_str = f"{v:.2f}" if isinstance(v, float) else str(v)
        print(f"║    • {k:<25}: {val_str:<45} ║")
    print(f"║    • Inference Latency        : {f'{res.neural_latency_ms:.1f} ms':<45} ║")
    print(f"╟{divider}╢")
    print(f"║ 📐 SYMBOLIC DECISION LAYER (Zen Engine DMN Execution)                       ║")
    for k, v in res.symbolic_result.items():
        val_str = f"{v:.2f}" if isinstance(v, float) else str(v)
        print(f"║    • {k:<25}: {val_str:<45} ║")
    print(f"║    • Symbolic Latency         : {res.symbolic_latency_us:<45} ║")
    print(f"╟{divider}╢")
    print(f"║ ⏱️  TOTAL PIPELINE LATENCY     : {f'{res.total_pipeline_latency_ms:.1f} ms':<45} ║")
    print(f"╚{border}╝\n")


def main():
    parser = argparse.ArgumentParser(
        description="Universal Neuro-Symbolic Meta-Engine CLI (Domain-Agnostic LLM + Zen Engine DMN)"
    )
    parser.add_argument(
        "--domain",
        type=str,
        default="expense_rules.json",
        help="Path to any JDM JSON rule artifact (e.g. domains/loan_underwriting_rules.json)."
    )
    parser.add_argument(
        "--text",
        type=str,
        help="Custom raw natural language text to process through the pipeline."
    )
    parser.add_argument(
        "--model",
        type=str,
        default=None,
        help="OpenCode model name (e.g. kimi-k3, deepseek-v4-pro)."
    )
    parser.add_argument(
        "--run-tests",
        action="store_true",
        help="Execute the full multi-domain automated test suite."
    )

    args = parser.parse_args()

    if args.text:
        engine = NeuroSymbolicEngine(default_model=args.model or "kimi-k3")
        rules_path = Path(args.domain)
        if not rules_path.exists() and Path("domains", args.domain).exists():
            rules_path = Path("domains", args.domain)

        print(f"\n🚀 Running Universal Pipeline on Domain [{rules_path.name}] with model [{args.model or 'kimi-k3'}]...")
        result = engine.process(text=args.text, rules=rules_path, model=args.model)
        display_generic_result(result)
    else:
        # Default action: run the interactive expense suite
        run_interactive_suite()


if __name__ == "__main__":
    main()
