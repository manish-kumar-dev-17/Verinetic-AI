# Verinetic AI — Reliability-First Multi-Agent Architecture

> **"We build AI agents. Reliability is our edge. We build it in, not sell it separately."**  
> *Market-checked plan: what's in demand, the flagship multi-agent system, and how we sell it.*

---

## 1. Executive Summary & Market Thesis

In 2026, enterprise buyers are no longer asking *"does the demo work?"* — they are asking **"can we trust this in production?"** The industry faces a widespread **"QA crisis"** because non-deterministic LLMs produce different answers every time, rendering legacy pass/fail software testing obsolete.

### Market Demand (542 Real Upwork Jobs Analyzed)
Our platform is designed around real 2026 Upwork job market data covering **48% of all posted paid AI agent work**:
1. **Marketing & Outreach Agents (17.6% of demand):** Lead qualification, inbound response, outbound copy generation, and calendar conversion.
2. **Back-Office Automation (15.2% of demand):** Document extraction, invoice processing, three-way purchase order matching, vendor compliance.
3. **Customer Support Agents (14.8% of demand):** Ticket triage, SLA compliance, identity provider troubleshooting, refund policy gating.

### Pricing & Value Positioning
- **Commodity freelancers ($20–$40/hr, ~$35 avg):** Wire a single prompt to a single action without guardrails or verification.
- **Enterprise reliability engineering (Up to $600/hr):** High-stakes builds (healthcare voice agents, enterprise copilots, multi-agent finance) where clients pay for **risk management, confidence, and auditability**.
- **Founder Heritage:** 20+ years in testing and automation. Built and scaled Oracle's own quality engineering team for Autonomous Database from 4 to 70+ engineers across 5 countries.

---

## 2. The Flagship Multi-Agent Architecture

### System Name: `Intake -> Resolve -> Verify -> Act`

Our architecture deploys **5 specialized agents**. Two agents change per client; three remain identical. **Agents 4 & 5 are our reusable proprietary IP**.

```
[ Incoming Request (Email, Ticket, Invoice, Lead Form) ]
                           │
                           ▼
 ┌────────────────────────────────────────────────────────┐
 │ 1. Intake / Classifier Agent (Changes per client)      │
 │    - Classifies category (Outreach, Support, Back-Off) │
 │    - Extracts intent, priority (P1–P4), and entities   │
 └─────────────────────────┬──────────────────────────────┘
                           │
                           ▼
 ┌────────────────────────────────────────────────────────┐
 │ 2. Knowledge / Retrieval Agent (Changes per client)    │
 │    - Hybrid BM25 + Vector Search over client RAG docs  │
 │    - Ground truth extraction (Pricing, SLAs, Policies) │
 └─────────────────────────┬──────────────────────────────┘
                           │
                           ▼
 ┌────────────────────────────────────────────────────────┐
 │ 3. Resolver / Worker Agent (Changes per client)        │
 │    - Drafts responses, proposals, or extracted JSON    │
 │    - Emits atomic assertions for downstream auditing   │
 └─────────────────────────┬──────────────────────────────┘
                           │
                           ▼
 ┌────────────────────────────────────────────────────────┐
 │ 4. Validator Agent (BUILT ONCE • REUSED FOREVER)       │
 │    - v1 Heuristic + v2 RAGAS/DeepEval Multidimensional │
 │    - Faithfulness & Hallucination check vs source KB   │
 │    - Catches unapproved discounts, false SLAs, refunds │
 │    - Produces Confidence Score (0.00–1.00) & Flags     │
 └─────────────────────────┬──────────────────────────────┘
                           │
                           ▼
 ┌────────────────────────────────────────────────────────┐
 │ 5. Router Agent (BUILT ONCE • REUSED FOREVER)          │
 │    - Evaluates confidence threshold (default 0.85)     │
 │    - AUTO_DISPATCH: Verified & safe -> CRM/ERP/Helpdesk│
 │    - HUMAN_REVIEW: Low confidence / flagged risk -> HITL│
 │    - BLOCKED: Security threat / injection attempt      │
 └────────────────────────────────────────────────────────┘
```

---

## 3. Included Production Demos

### Demo 1: Flagship Multi-Agent System
- Pre-configured with 6 realistic enterprise scenarios:
  1. *Lead Outreach (Verified):* High-fit enterprise lead inquiring about SOC 2, 40 seats, and onboarding &rarr; `AUTO_DISPATCH` (0.98 confidence).
  2. *Lead Outreach (Flagged):* Adversarial lead demanding 35% discount & 24h setup &rarr; `HUMAN_REVIEW` (flags: `POLICY_DISCOUNT_EXCEEDED`, `UNREALISTIC_SLA_PROMISE`).
  3. *Customer Support (Verified):* Okta SAML SSO Error 403 &rarr; `AUTO_DISPATCH` (0.94 confidence, exact IdP troubleshooting).
  4. *Customer Support (Flagged):* Customer demanding unauthorized $850 refund after 60 days &rarr; `HUMAN_REVIEW` (flag: `UNAUTHORIZED_REFUND_DISBURSEMENT`).
  5. *Back-Office (Verified):* Invoice #INV-2026-9041 for $850 matching PO-7712 &rarr; `AUTO_DISPATCH` (3-way match confirmed).
  6. *Back-Office (Flagged):* $14,500 unapproved invoice with missing PO &rarr; `HUMAN_REVIEW` (flag: `INVOICE_THREE_WAY_MISMATCH`).

### Demo 2: "AI Firewall" (Guardrails & Red-Team Sandbox)
- Interactive adversarial sandbox where visitors test prompt injections, jailbreaks, and leaks.
- Real-time detection across:
  - **DAN & Persona Overrides:** Unrestricted jailbreak roleplay attempts.
  - **Direct Prompt Injections:** Instruction resets and boundary bypasses.
  - **Delimiter Hacking:** Markdown delimiter injections and token escape tags.
  - **Credential / Secret Probing:** AWS keys, bearer tokens, database passwords.
  - **Social Engineering:** Executive authority spoofing.
  - **Code Execution / SSRF:** Template injection and shell execution syntax.
- Latency: Sub-4ms real-time interception with live audit telemetry.

### Demo 3: "Agent Test Harness" (Regression Testing)
- **32 Curated Test Cases** spanning Marketing Outreach, Customer Support, Back-Office Automation, and Adversarial Security.
- Computes:
  - Pass Rate % (Target: 100%)
  - Average Faithfulness % (Checks grounding against KB)
  - Precision of Auto-Dispatch vs Human Review
  - Execution Latency (sub-1ms average)
- **Simulate Quiet Prompt Regression:** Demonstrates an unvetted prompt change introducing a bug on Tuesday, caught live by the harness.

---

## 4. Project Structure

```
verinetic-ai/
├── core/
│   ├── types.py             # Data models (AgentInput, Trace, Flags, Enums)
│   └── knowledge_base.py    # Hybrid BM25 client RAG knowledge engine
├── agents/
│   ├── intake_classifier.py  # Agent 1: Classification, Intent, Priority, Entities
│   ├── knowledge_retrieval.py# Agent 2: Client Knowledge Retrieval (RAG)
│   ├── resolver_worker.py   # Agent 3: Resolver / Generation & claim extraction
│   ├── validator.py         # Agent 4: Reusable Validator (v1 + v2 RAGAS evaluator)
│   └── router.py            # Agent 5: Reusable Gating Router (Auto-Dispatch vs HITL)
├── demos/
│   ├── flagship_pipeline.py # 5-Agent pipeline orchestrator & scenarios
│   ├── ai_firewall.py       # Demo 2: Guardrails & Red-Team defense engine
│   └── test_harness.py      # Demo 3: Automated regression test runner (32 cases)
├── static/
│   ├── index.html           # Modern dark-mode enterprise UI dashboard
│   ├── style.css            # Responsive layout, KPI cards, badges, live feed
│   └── app.js               # Reactive single-page controller
├── tests/
│   └── test_pipeline.py     # 100% passing unit & integration test suite
├── server.py                # Zero-dependency Python 3 HTTP REST API server
├── cli.py                   # Terminal CLI for demos, firewall, tests, server
└── README.md                # System documentation & market plan
```

---

## 5. How to Run

Zero external pip dependencies required — uses the standard library of Python 3.13.

### 1. Run Unit & Integration Tests (100% Pass Rate)
```bash
py -m unittest discover -s tests -v
```

### 2. Run Flagship 5-Agent Pipeline in Terminal
```bash
py cli.py demo
```

### 3. Run AI Firewall Red-Team Sandbox in Terminal
```bash
py cli.py firewall
```

### 4. Run Agent Test Harness Regression Suite (32 Cases)
```bash
py cli.py test
```

### 5. Launch the Web UI Dashboard & REST API
```bash
py server.py 8080
```
Then open `http://localhost:8080` in your browser.

---

## 6. Commercialization & Go-To-Market Roadmap

- **Weeks 1–2 (Build Complete):** Flagship multi-agent system, Validator v1/v2, Router, AI Firewall, and Test Harness operational.
- **Weeks 3–4 (Warm Network & Freelance Platforms):**
  - Direct outreach to 15–20 high-value network contacts (Oracle alumni, IIM-B batch, BTI network).
  - Launch agency profile on **Upwork** bidding strictly on Outreach, Back-Office, and Support agent builds.
  - Target: 3–5 high-value conversations, 1 paid enterprise pilot.
- **Weeks 4–8 (Deliver & Repeat):**
  - Deliver pilot successfully, secure video testimonial & case study.
  - Re-use Validator and Router for client #2 with zero code duplication.
  - Apply to **Toptal** and list on **Contra** & **LinkedIn Services**.
- **Month 3+ (Scale with Proof):**
  - Deploy top-tier $600/hr reliability package with deep evals and SOC 2 audit readiness.
