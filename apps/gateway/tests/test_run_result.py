import asyncio
from unittest.mock import AsyncMock

from routers import orchestrator


def test_failed_evaluation_replaces_previous_patient_package(monkeypatch):
    patient_id = "P001"
    state = {"events": [], "completed": False}
    monkeypatch.setattr(orchestrator, "runs", {patient_id: state})
    monkeypatch.setattr(orchestrator, "arbitration_results", {})
    monkeypatch.setattr(orchestrator, "hitl_packages", {patient_id: {"final_verdict": "JUSTIFIED"}})
    monkeypatch.setattr(orchestrator, "run_client_agent", AsyncMock(side_effect=RuntimeError("specialist unavailable")))

    async def evaluate():
        await orchestrator._execute_run(patient_id, {"prescribed_action": "demo action"})
        return await orchestrator.get_hitl_package(patient_id)

    result = asyncio.run(evaluate())
    assert state["completed"]
    assert result["prescribed_action"] == "demo action"
    assert result["final_verdict"] == "NEEDS_REVIEW"
    assert result["needs_human_review"]
    assert state["events"][-1]["final_verdict"] == result["final_verdict"]
