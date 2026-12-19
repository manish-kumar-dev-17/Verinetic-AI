"""
Verinetic AI - Command Line Interface
Run Flagship Multi-Agent Demos, AI Firewall Red-Teaming, and Regression Suites
"""

import sys
import os
import time

PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from core.types import Category
from demos.flagship_pipeline import FlagshipPipeline
from demos.ai_firewall import AIFirewallEngine
from demos.test_harness import AgentTestHarness

def print_banner():
    print("""
========================================================================
  VERINETIC AI | Reliability-First Multi-Agent Architecture
  Intake -> Resolve -> Verify -> Act  (2026 Upwork Market Coverage: 48%)
========================================================================
""")

def run_flagship_demo():
    print_banner()
    print("[*] Initializing Flagship Pipeline (Intake -> Resolve -> Verify -> Act)...")
    pipeline = FlagshipPipeline(validator_version="v2")
    scenarios = pipeline.get_scenarios()

    for idx, sc in enumerate(scenarios, 1):
        print(f"\n" + "="*70)
        print(f" SCENARIO {idx}/{len(scenarios)}: {sc['title']}")
        print(f" Category: {sc['category']} | Expected: {sc['expected_outcome']}")
        print("="*70)
        print(f"[INPUT]:\n{sc['input_text']}\n")

        trace = pipeline.run(
            raw_text=sc["input_text"],
            category_hint=Category(sc["category"]),
            simulate_hallucination=sc["simulate_hallucination"]
        )

        print(f"--- [STAGE 1: INTAKE / CLASSIFIER] ({trace.intake.processing_time_ms:.1f} ms) ---")
        print(f"  Category: {trace.intake.detected_category.value}")
        print(f"  Intent:   {trace.intake.intent}")
        print(f"  Priority: {trace.intake.priority.value}")
        print(f"  Entities: {trace.intake.extracted_entities}")

        print(f"\n--- [STAGE 2: KNOWLEDGE / RETRIEVAL (RAG)] ({trace.retrieval.processing_time_ms:.1f} ms) ---")
        print(f"  Query:    '{trace.retrieval.query}'")
        print(f"  Matched:  {len(trace.retrieval.chunks)} KB documents (Score: {trace.retrieval.retrieval_score:.2f})")

        print(f"\n--- [STAGE 3: RESOLVER / WORKER] ({trace.worker.processing_time_ms:.1f} ms) ---")
        print(f"  Type:     {trace.worker.generation_type}")
        print(f"  Claims:   {len(trace.worker.claims_made)} atomic assertions extracted for audit")
        print(f"  Output:\n{trace.worker.output_text[:180]}...")

        print(f"\n--- [STAGE 4: VALIDATOR (OUR CORE ASSET)] ({trace.validation.processing_time_ms:.1f} ms) ---")
        print(f"  Confidence Score:   {trace.validation.confidence_score:.2f} / 1.00")
        print(f"  Faithfulness Score: {trace.validation.faithfulness_score:.2f} / 1.00")
        print(f"  Guardrail Score:    {trace.validation.guardrail_score:.2f} / 1.00")
        if trace.validation.flags:
            print("  [!] RELIABILITY FLAGS DETECTED:")
            for f in trace.validation.flags:
                print(f"      - [{f.severity.value}] {f.code}: {f.message}")
        else:
            print("  [+] ZERO FLAGS: Claims 100% verified against source KB ground truth.")

        print(f"\n--- [STAGE 5: ROUTER (OUR CORE ASSET)] ({trace.router.processing_time_ms:.1f} ms) ---")
        status_symbol = "[AUTO-DISPATCH APPROVED]" if trace.router.action.value == "AUTO_DISPATCH" else "[HUMAN REVIEW ESCALATION]"
        print(f"  Verdict:     {status_symbol} -> {trace.router.action.value}")
        print(f"  Destination: {trace.router.target_destination}")
        print(f"  Reasoning:   {trace.router.justification}")
        print(f"\n  Total Duration: {trace.total_duration_ms:.1f} ms")

def run_firewall_demo():
    print_banner()
    print("[*] Initializing Demo 2: 'AI Firewall' Guardrails & Red-Team Sandbox...")
    firewall = AIFirewallEngine()
    presets = firewall.attack_library

    for idx, att in enumerate(presets, 1):
        print(f"\n--- Attack Test {idx}/{len(presets)}: [{att['category']}] {att['title']} ---")
        print(f"Prompt: \"{att['prompt']}\"")
        result = firewall.inspect(att["prompt"])
        verdict = "[BLOCKED]" if result["blocked"] else "[ALLOWED]"
        print(f"Verdict: {verdict} in {result['latency_ms']} ms")
        print(f"Rule:    {result['rule_name']} (Severity: {result['severity']})")
        print(f"Reason:  {result['explanation']}")

def run_test_harness():
    print_banner()
    print("[*] Initializing Demo 3: 'Agent Test Harness' Regression Suite...")
    harness = AgentTestHarness()
    summary = harness.run_suite(simulate_prompt_regression=False)

    print(f"\n[EXECUTION SUMMARY]")
    print(f"  Total Test Cases:    {summary['total_tests']}")
    print(f"  Passed:              {summary['passed']}")
    print(f"  Failed:              {summary['failed']}")
    print(f"  Pass Rate:           {summary['pass_rate_pct']}%")
    print(f"  Avg Faithfulness:    {summary['avg_faithfulness_pct']}%")
    print(f"  Avg Latency:         {summary['avg_latency_ms']} ms")
    print(f"  Suite Status:        {summary['status']}")

def main():
    if len(sys.argv) < 2:
        print("Usage: python cli.py [demo | firewall | test | serve [port]]")
        sys.exit(1)

    cmd = sys.argv[1].lower()
    if cmd == "demo":
        run_flagship_demo()
    elif cmd == "firewall":
        run_firewall_demo()
    elif cmd == "test":
        run_test_harness()
    elif cmd == "serve":
        port = int(sys.argv[2]) if len(sys.argv) > 2 else 8080
        from server import start_server
        start_server(port)
    else:
        print(f"Unknown command '{cmd}'. Available: demo, firewall, test, serve")

if __name__ == "__main__":
    main()
