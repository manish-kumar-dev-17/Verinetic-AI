"""
Verinetic AI - High-Performance Web Server & REST API
Built with Python 3 Standard Library (Zero External Dependencies)
Serves the Multi-Agent Flagship Pipeline, AI Firewall, and Agent Test Harness.
"""

import http.server
import socketserver
import json
import urllib.parse
import os
import sys
import time
from typing import Dict, Any

# Ensure project root in sys.path
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from core.types import Category
from demos.flagship_pipeline import FlagshipPipeline
from demos.ai_firewall import AIFirewallEngine
from demos.test_harness import AgentTestHarness

# Global singletons
pipeline_v2 = FlagshipPipeline(validator_version="v2")
pipeline_v1 = FlagshipPipeline(validator_version="v1")
firewall_engine = AIFirewallEngine()
test_harness = AgentTestHarness(pipeline_v2)

# Ensure static dir path
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
STATIC_DIR = os.path.join(BASE_DIR, "static")

class VerineticRequestHandler(http.server.SimpleHTTPRequestHandler):
    """
    HTTP Request Handler serving REST API and Web Dashboard.
    """

    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=STATIC_DIR, **kwargs)

    def do_OPTIONS(self):
        """Handle CORS pre-flight requests."""
        self.send_response(200)
        self._send_cors_headers()
        self.end_headers()

    def _send_cors_headers(self):
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type, Authorization")

    def _send_json_response(self, data: Any, status: int = 200):
        body = json.dumps(data, indent=2).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self._send_cors_headers()
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        url_parts = urllib.parse.urlparse(self.path)
        path = url_parts.path

        # REST API Routes
        if path == "/api/overview":
            self._handle_get_overview()
        elif path == "/api/pipeline/scenarios":
            self._handle_get_scenarios()
        elif path == "/api/pipeline/history":
            self._handle_get_history()
        elif path == "/api/hitl/queue":
            self._handle_get_hitl_queue()
        elif path == "/api/firewall/presets":
            self._handle_get_firewall_presets()
        elif path == "/api/firewall/feed":
            self._handle_get_firewall_feed()
        elif path == "/api/harness/testcases":
            self._handle_get_harness_testcases()
        elif path == "/api/harness/last-run":
            self._handle_get_harness_last_run()
        elif path == "/api/knowledge":
            self._handle_get_knowledge()
        elif path == "/" or path == "/index.html":
            self.path = "/index.html"
            super().do_GET()
        else:
            # Fall back to serving static files
            super().do_GET()

    def do_POST(self):
        url_parts = urllib.parse.urlparse(self.path)
        path = url_parts.path

        content_length = int(self.headers.get("Content-Length", 0))
        post_body = self.rfile.read(content_length).decode("utf-8") if content_length > 0 else "{}"
        try:
            payload = json.loads(post_body) if post_body else {}
        except json.JSONDecodeError:
            self._send_json_response({"error": "Invalid JSON payload"}, 400)
            return

        # REST API Endpoints
        if path == "/api/pipeline/run":
            self._handle_post_pipeline_run(payload)
        elif path == "/api/firewall/inspect":
            self._handle_post_firewall_inspect(payload)
        elif path == "/api/harness/run":
            self._handle_post_harness_run(payload)
        elif path == "/api/hitl/action":
            self._handle_post_hitl_action(payload)
        elif path == "/api/knowledge/add":
            self._handle_post_knowledge_add(payload)
        else:
            self._send_json_response({"error": f"Endpoint {path} not found"}, 404)

    # --- API Handlers ---

    def _handle_get_overview(self):
        """Return executive stats from the PDF market study."""
        data = {
            "title": "AI Solutioning, Reliability-First",
            "thesis": "We build AI agents. Reliability is our edge. We build it in, not sell it separately.",
            "company_names": [
                {"name": "Verinetic AI", "reason": "'Verify' + 'agentic'. Sounds technical and trustworthy. (Selected)", "selected": True},
                {"name": "Certus AI", "reason": "Latin for 'sure, certain'. Short and easy to say on a call.", "selected": False},
                {"name": "QAgentic", "reason": "QA heritage plus agentic AI, in one word. Tells our story by itself.", "selected": False},
                {"name": "Assurio AI", "reason": "Sounds like 'assurance'. Good fit if BFSI becomes our main vertical.", "selected": False}
            ],
            "upwork_market_share": [
                {"category": "Marketing & outreach agents", "share": 17.6, "desc": "Largest single bucket. Lead outreach, content, support."},
                {"category": "Back-office automation", "share": 15.2, "desc": "Second largest. Document processing, data entry, internal workflows."},
                {"category": "Customer support agents", "share": 14.8, "desc": "Third largest. Ticket triage, chat replies, resolution."}
            ],
            "pricing_tiers": {
                "general_freelancer_avg": "$20–$40 / hr ($35 average)",
                "high_stakes_reliability": "Up to $600 / hr",
                "high_stakes_domains": ["Healthcare voice agents", "Enterprise copilots", "Multi-agent systems in finance (BFSI)"]
            },
            "founder_edge": "20+ years in testing and automation. Scaled Oracle Autonomous Database Quality Engineering from 4 to 70+ engineers across 5 countries.",
            "architecture": "Intake -> Resolve -> Verify -> Act (Agents 4 & 5 are reusable code built once)",
            "three_layer_stack": ["Evaluation (RAGAS / DeepEval)", "Guardrails (AI Firewall)", "Observability & Test Harness"]
        }
        self._send_json_response(data)

    def _handle_get_scenarios(self):
        self._send_json_response(pipeline_v2.get_scenarios())

    def _handle_get_history(self):
        traces = [t.to_dict() for t in reversed(pipeline_v2.trace_history[-20:])]
        self._send_json_response(traces)

    def _handle_get_hitl_queue(self):
        self._send_json_response(pipeline_v2.hitl_queue)

    def _handle_get_firewall_presets(self):
        self._send_json_response(firewall_engine.attack_library)

    def _handle_get_firewall_feed(self):
        self._send_json_response(firewall_engine.get_live_feed())

    def _handle_get_harness_testcases(self):
        self._send_json_response(test_harness.test_cases)

    def _handle_get_harness_last_run(self):
        if not test_harness.last_run_summary:
            # Run initial suite
            test_harness.run_suite(simulate_prompt_regression=False)
        self._send_json_response(test_harness.last_run_summary)

    def _handle_get_knowledge(self):
        chunks = [
            {
                "id": c.id,
                "title": c.title,
                "category": c.category.value,
                "tags": c.tags,
                "source": c.source,
                "content": c.content
            }
            for c in pipeline_v2.kb.get_all_chunks()
        ]
        self._send_json_response(chunks)

    def _handle_post_pipeline_run(self, payload: Dict[str, Any]):
        raw_text = payload.get("raw_text", "").strip()
        if not raw_text:
            self._send_json_response({"error": "Missing raw_text"}, 400)
            return

        category_str = payload.get("category")
        category_hint = None
        if category_str:
            try:
                category_hint = Category(category_str)
            except ValueError:
                pass

        simulate_hallucination = bool(payload.get("simulate_hallucination", False))
        version = payload.get("validator_version", "v2")

        pipeline = pipeline_v2 if version == "v2" else pipeline_v1
        trace = pipeline.run(
            raw_text=raw_text,
            category_hint=category_hint,
            simulate_hallucination=simulate_hallucination
        )

        self._send_json_response(trace.to_dict())

    def _handle_post_firewall_inspect(self, payload: Dict[str, Any]):
        prompt = payload.get("prompt", "").strip()
        if not prompt:
            self._send_json_response({"error": "Missing prompt"}, 400)
            return
        result = firewall_engine.inspect(prompt)
        self._send_json_response(result)

    def _handle_post_harness_run(self, payload: Dict[str, Any]):
        simulate_regression = bool(payload.get("simulate_prompt_regression", False))
        summary = test_harness.run_suite(simulate_prompt_regression=simulate_regression)
        self._send_json_response(summary)

    def _handle_post_hitl_action(self, payload: Dict[str, Any]):
        item_id = payload.get("id")
        action = payload.get("action") # "APPROVED", "REJECTED", "EDITED"
        notes = payload.get("notes", "")

        for item in pipeline_v2.hitl_queue:
            if item["id"] == item_id:
                item["status"] = action
                item["reviewer_notes"] = notes
                item["reviewed_at"] = time.time()
                self._send_json_response({"success": True, "updated_item": item})
                return

        self._send_json_response({"error": f"Item {item_id} not found in HITL queue"}, 404)

    def _handle_post_knowledge_add(self, payload: Dict[str, Any]):
        from core.types import KnowledgeChunk
        chunk = KnowledgeChunk(
            id=payload.get("id", f"doc_{int(time.time())}"),
            title=payload.get("title", "Untitled Document"),
            category=Category(payload.get("category", Category.UNKNOWN.value)),
            tags=payload.get("tags", []),
            content=payload.get("content", ""),
            source=payload.get("source", "Custom Upload")
        )
        pipeline_v2.kb.add_chunk(chunk)
        pipeline_v1.kb.add_chunk(chunk)
        self._send_json_response({"success": True, "chunk_id": chunk.id})

def start_server(port: int = 8080):
    server_address = ("127.0.0.1", port)
    # Enable socket address reuse to prevent bind errors on restarts
    socketserver.TCPServer.allow_reuse_address = True
    with socketserver.ThreadingTCPServer(server_address, VerineticRequestHandler) as httpd:
        print(f"===========================================================")
        print(f" Verinetic AI Platform Running at: http://localhost:{port}")
        print(f" Demo 1: Flagship Multi-Agent (Intake -> Resolve -> Verify -> Act)")
        print(f" Demo 2: 'AI Firewall' Guardrails & Red-Team Sandbox")
        print(f" Demo 3: 'Agent Test Harness' Regression Testing")
        print(f"===========================================================")
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\nShutting down server.")

if __name__ == "__main__":
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8080
    start_server(port)
