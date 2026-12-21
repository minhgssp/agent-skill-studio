"""
Workflow DAG / State Machine Template (LangGraph & Python Pipeline Architecture)
May đo theo chuẩn Matryoshka Fractal Framework & Enterprise Guardrails 2026.
"""

from typing import TypedDict, Annotated, List, Dict, Any, Optional, Callable
import operator
import sys


# ============================================================================
# 1. STATE SCHEMA (Quản lý trạng thái tập trung có cấu trúc)
# ============================================================================
class WorkflowState(TypedDict):
    task_id: str
    raw_input: Dict[str, Any]
    normalized_data: Optional[Dict[str, Any]]
    cognitive_insights: Annotated[List[str], operator.add]
    audit_score: float
    validation_passed: bool
    error_log: Annotated[List[str], operator.add]
    iteration_count: int


# ============================================================================
# 2. DETERMINISTIC NODES (Độ tự do thấp - Mã Python xử lý tất định)
# ============================================================================
def ingestion_node(state: WorkflowState) -> Dict[str, Any]:
    """Khâu 1: Tiếp nhận và chuẩn hóa dữ liệu đầu vào tất định."""
    print(f"[*] Ingesting task: {state.get('task_id')}")
    raw = state.get("raw_input", {})
    if not raw:
        return {"error_log": ["Input payload is empty."]}
    
    # Chuẩn hóa cấu trúc
    normalized = {k.strip().lower(): v for k, v in raw.items()}
    return {"normalized_data": normalized}


def deterministic_audit_node(state: WorkflowState) -> Dict[str, Any]:
    """Khâu 3: Kiểm toán số học / Delta = 0 bằng thuật toán cứng."""
    print("[*] Running deterministic verification...")
    # Giả định kiểm tra tính nhất quán
    passed = state.get("normalized_data") is not None
    score = 100.0 if passed else 0.0
    return {
        "validation_passed": passed,
        "audit_score": score,
        "iteration_count": state.get("iteration_count", 0) + 1
    }


# ============================================================================
# 3. COGNITIVE NODES (Độ tự do cao - Gọi Agent / LLM nhận thức)
# ============================================================================
def cognitive_reasoning_node(
    state: WorkflowState,
    cognitive_fn: Optional[Callable[[Dict[str, Any]], str]] = None,
) -> Dict[str, Any]:
    """Khâu 2: Hook gọi Worker Subagent xử lý nhận thức phức tạp.

    Gắn hàm gọi thực tế qua `invoke_subagent` hoặc `run_workflow` [Antigravity Native].
    Mặc định raise NotImplementedError nếu chưa truyền `cognitive_fn` (cấm stub cứng).
    """
    print("[*] Calling Cognitive Subagent for deep analysis...")
    data = state.get("normalized_data") or {}
    if cognitive_fn is None:
        raise NotImplementedError(
            "Inject a cognitive_fn backed by invoke_subagent / run_workflow [Antigravity Native]."
        )
    insight = cognitive_fn(data)
    return {"cognitive_insights": [insight]}


# ============================================================================
# 4. CONDITIONAL EDGES & SAFETY GUARDRAILS (Điều kiện rẽ nhánh & Ngắt lặp)
# ============================================================================
def route_after_audit(state: WorkflowState) -> str:
    """Rẽ nhánh an toàn: Đạt chuẩn -> Hoàn thành; Lỗi -> Tối đa 3 lần sửa."""
    max_retries = 3
    if state.get("validation_passed", False) and state.get("audit_score", 0) >= 90.0:
        return "FINISH"
    
    if state.get("iteration_count", 0) >= max_retries:
        print("[!] Max retries reached. Forcing failure exit to prevent loop.")
        return "FAILED_EXIT"
    
    return "RETRY"


# ============================================================================
# 5. EXECUTION PIPELINE ENTRYPOINT
# ============================================================================
def execute_pipeline(
    input_payload: Dict[str, Any],
    cognitive_fn: Optional[Callable[[Dict[str, Any]], str]] = None,
) -> WorkflowState:
    """Điều phối toàn trình pipeline."""
    initial_state: WorkflowState = {
        "task_id": "WF-2026-TASK-001",
        "raw_input": input_payload,
        "normalized_data": None,
        "cognitive_insights": [],
        "audit_score": 0.0,
        "validation_passed": False,
        "error_log": [],
        "iteration_count": 0
    }
    
    # Bước 1: Ingestion
    s1 = {**initial_state, **ingestion_node(initial_state)}
    
    # Bước 2: Cognitive Reasoning (truyền cognitive_fn từ bộ điều phối thực tế)
    s2 = {**s1, **cognitive_reasoning_node(s1, cognitive_fn=cognitive_fn)}
    
    # Bước 3: Audit
    s3 = {**s2, **deterministic_audit_node(s2)}
    
    # Bước 4: Kiểm tra điều kiện rẽ nhánh
    decision = route_after_audit(s3)
    print(f"[*] Pipeline decision: {decision}")
    
    return s3


if __name__ == "__main__":
    sample_input = {"Customer_Name": "Công ty ABC", "Contract_Amount": 150000000}
    try:
        res = execute_pipeline(sample_input)
        print(f"[+] Final State: Audit Score = {res['audit_score']}, Passed = {res['validation_passed']}")
    except NotImplementedError as exc:
        print(f"[!] Reference DAG skeleton ready; wire cognitive_fn before running: {exc}")
