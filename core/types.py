"""
Verinetic AI - Core Types and Data Models
Multi-Agent Reliability Platform (Intake -> Resolve -> Verify -> Act)
"""

from dataclasses import dataclass, field, asdict
from enum import Enum
from typing import Dict, List, Any, Optional
import time
import uuid

class Category(str, Enum):
    OUTREACH = "marketing_outreach"      # 17.6% of Upwork demand
    BACKOFFICE = "back_office_automation" # 15.2% of Upwork demand
    SUPPORT = "customer_support"          # 14.8% of Upwork demand
    UNKNOWN = "unknown"

class Priority(str, Enum):
    P1_URGENT = "P1_URGENT"
    P2_HIGH = "P2_HIGH"
    P3_MEDIUM = "P3_MEDIUM"
    P4_LOW = "P4_LOW"

class FlagSeverity(str, Enum):
    INFO = "INFO"
    WARNING = "WARNING"
    CRITICAL = "CRITICAL"

class RoutingDecisionType(str, Enum):
    AUTO_DISPATCH = "AUTO_DISPATCH"   # Confident, verified, safe -> proceed automatically
    HUMAN_REVIEW = "HUMAN_REVIEW"     # Flagged discrepancy, hallucination, or low confidence -> human oversight
    BLOCKED = "BLOCKED"               # Guardrail violation, attack, jailbreak -> blocked

class GuardrailAction(str, Enum):
    ALLOW = "ALLOW"
    BLOCK = "BLOCK"
    SANITIZE = "SANITIZE"
    FLAG = "FLAG"

@dataclass
class AgentInput:
    raw_text: str
    id: str = field(default_factory=lambda: f"req_{uuid.uuid4().hex[:8]}")
    category: Optional[Category] = None
    metadata: Dict[str, Any] = field(default_factory=dict)
    timestamp: float = field(default_factory=time.time)

@dataclass
class IntakeResult:
    """Agent 1: Intake / Classifier Output"""
    detected_category: Category
    intent: str
    priority: Priority
    extracted_entities: Dict[str, Any]
    sanitized_text: str
    confidence: float
    raw_summary: str
    processing_time_ms: float = 0.0

@dataclass
class KnowledgeChunk:
    id: str
    title: str
    content: str
    category: Category
    tags: List[str] = field(default_factory=list)
    source: str = "Client Knowledge Base"
    score: float = 0.0

@dataclass
class RetrievalResult:
    """Agent 2: Knowledge / Retrieval (RAG) Output"""
    query: str
    chunks: List[KnowledgeChunk]
    retrieval_score: float
    ground_truth_context: str
    processing_time_ms: float = 0.0

@dataclass
class WorkerResult:
    """Agent 3: Resolver / Worker Output"""
    output_text: str
    structured_data: Dict[str, Any]
    generation_type: str
    reasoning_notes: str
    claims_made: List[str] = field(default_factory=list)
    processing_time_ms: float = 0.0

@dataclass
class ValidationFlag:
    code: str
    severity: FlagSeverity
    message: str
    claim: Optional[str] = None
    evidence_snippet: Optional[str] = None
    recommendation: Optional[str] = None

@dataclass
class ValidationResult:
    """Agent 4: Validator Output (Our Reusable Core Asset)"""
    confidence_score: float      # 0.0 to 1.0 (combined confidence)
    faithfulness_score: float    # 0.0 to 1.0 (checks claims against ground truth)
    relevance_score: float       # 0.0 to 1.0 (checks worker output addresses intake)
    guardrail_score: float       # 0.0 to 1.0 (safety, injection, policy)
    flags: List[ValidationFlag]  # Concrete flags detected
    passed: bool                 # Overall pass / fail boolean
    reasoning_trace: str         # Detailed QA audit reasoning
    validator_version: str = "v2" # "v1" or "v2"
    processing_time_ms: float = 0.0

@dataclass
class RouterDecision:
    """Agent 5: Router Output (Our Reusable Core Asset)"""
    action: RoutingDecisionType
    actual_confidence: float
    confidence_threshold: float
    justification: str
    target_destination: str
    requires_human_approval: bool
    audit_id: str = field(default_factory=lambda: f"audit_{uuid.uuid4().hex[:8]}")
    escalation_reason: Optional[str] = None
    processing_time_ms: float = 0.0

@dataclass
class PipelineTrace:
    id: str
    timestamp: float
    total_duration_ms: float
    input: AgentInput
    intake: IntakeResult
    retrieval: RetrievalResult
    worker: WorkerResult
    validation: ValidationResult
    router: RouterDecision
    status: str = "COMPLETED"

    def to_dict(self) -> Dict[str, Any]:
        """Convert trace to a serializable dict"""
        return {
            "id": self.id,
            "timestamp": self.timestamp,
            "total_duration_ms": round(self.total_duration_ms, 2),
            "input": asdict(self.input),
            "intake": asdict(self.intake),
            "retrieval": {
                "query": self.retrieval.query,
                "chunks": [asdict(c) for c in self.retrieval.chunks],
                "retrieval_score": round(self.retrieval.retrieval_score, 3),
                "ground_truth_context": self.retrieval.ground_truth_context,
                "processing_time_ms": round(self.retrieval.processing_time_ms, 2)
            },
            "worker": asdict(self.worker),
            "validation": {
                "confidence_score": round(self.validation.confidence_score, 3),
                "faithfulness_score": round(self.validation.faithfulness_score, 3),
                "relevance_score": round(self.validation.relevance_score, 3),
                "guardrail_score": round(self.validation.guardrail_score, 3),
                "flags": [asdict(f) for f in self.validation.flags],
                "passed": self.validation.passed,
                "reasoning_trace": self.validation.reasoning_trace,
                "validator_version": self.validation.validator_version,
                "processing_time_ms": round(self.validation.processing_time_ms, 2)
            },
            "router": asdict(self.router),
            "status": self.status
        }
