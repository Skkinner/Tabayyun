from app.modules.discovery import repository
from app.modules.discovery.services import problem as problem_service


def get_problem(project_id):
    return problem_service.get_approved(project_id)


def get_module_summary():
    active = 0
    pending = 0
    last_activity = None
    for interview in repository.list_interviews():
        active = active + 1
        latest = problem_service.get_latest(interview["project_id"])
        if interview["finished"] and latest is not None and latest["status"] != "approved":
            pending = pending + 1
        if last_activity is None or interview["updated_at"] > last_activity:
            last_activity = interview["updated_at"]
    return {
        "module": "discovery",
        "active": active,
        "pendingReviews": pending,
        "lastActivityAt": last_activity,
    }
