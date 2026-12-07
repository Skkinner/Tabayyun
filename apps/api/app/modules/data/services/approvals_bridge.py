"""Approval handlers (Member 3): a decision made outside the data pages (the approvals API or the
agent drawer) is applied to the cleaning or matching session it came from.

The module opens every request with `on_decide` set to one of the keys below and puts what it needs
in the request context (dataset / match ids). core.approvals calls the handler after it stores the
decision. Applying it here calls the module's own decide(), which tells core again; core treats the
same decision twice as a no-op, so there is no loop.

Known limit: once core has a decision, changing it from the data page is logged but core keeps the
first one (core answers 409 to a changed decision).
"""
from __future__ import annotations

import logging
from typing import Any

from . import cleaning, matching, project_link

log = logging.getLogger("talia.data.approvals")

CLEANING = cleaning.APPROVAL_HANDLER
MATCHING = matching.APPROVAL_HANDLER


def _project_id(request: Any) -> str:
    scope = getattr(request, "scope", None)
    project_id = getattr(scope, "project_id", None)
    if not project_id:
        raise ValueError("approval request has no project")
    return project_id


def on_cleaning_decided(request: Any, context: dict[str, Any]) -> None:
    """approved / rejected on an ambiguous cleaning operation. A request that is not the session's
    current one (closed when the plan was made again) is ignored."""
    if request.status not in ("approved", "rejected"):
        return
    decision = request.status
    session = cleaning.session_for(str(context["dataset_id"]), _project_id(request))
    op_id = str(context["operation_id"])
    step = next((s for s in session.steps if s.id == op_id), None)
    if step is None or step.request_id != request.id or step.decision == decision:
        return
    cleaning.decide(session, [(op_id, decision)])
    project_link.cleaning_stage(_project_id(request), session)
    log.info("cleaning %s %s from the approvals API", op_id, decision)


def on_match_decided(request: Any, context: dict[str, Any]) -> None:
    """accepted / rejected on a match that needed review."""
    if request.status not in ("approved", "rejected"):
        return
    decision = "accepted" if request.status == "approved" else "rejected"
    session = matching.session_for(_project_id(request), str(context["left_dataset_id"]),
                                   str(context["right_dataset_id"]))
    match_id = str(context["match_id"])
    match = next((m for m in session.matches if m.id == match_id), None)
    if match is None or session.requests.get(match_id) != request.id or match.status == decision:
        return   # unknown, or an older run's question (closed when matching ran again)
    matching.decide(session, [(match_id, decision)])
    project_link.integration_stage(_project_id(request), session)
    log.info("match %s %s from the approvals API", match_id, decision)


def register() -> None:
    """Called once when the router is imported."""
    from app.core import approvals as core_approvals

    core_approvals.register_handler(CLEANING, on_cleaning_decided)
    core_approvals.register_handler(MATCHING, on_match_decided)
