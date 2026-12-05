import json

from sqlmodel import Session, SQLModel, select

from app.modules.discovery import core_bridge
from app.modules.discovery.models import (
    DiscoveryFeasibilityRow,
    DiscoveryInterviewRow,
    DiscoveryMessageRow,
    DiscoveryProblemRow,
    DiscoveryReportRow,
)

_ready = {"engine": None}


def get_session():
    engine = core_bridge.get_engine()
    if _ready["engine"] is not engine:
        tables = [
            DiscoveryMessageRow.__table__,
            DiscoveryProblemRow.__table__,
            DiscoveryInterviewRow.__table__,
            DiscoveryFeasibilityRow.__table__,
            DiscoveryReportRow.__table__,
        ]
        SQLModel.metadata.create_all(engine, tables=tables)
        _ready["engine"] = engine
    return Session(engine)


def list_messages(project_id):
    with get_session() as session:
        statement = (
            select(DiscoveryMessageRow)
            .where(DiscoveryMessageRow.project_id == project_id)
            .order_by(DiscoveryMessageRow.position)
        )
        rows = session.exec(statement).all()
        result = []
        for row in rows:
            result.append({"message": json.loads(row.data), "question_key": row.question_key})
        return result


def add_messages(project_id, items):
    with get_session() as session:
        statement = select(DiscoveryMessageRow).where(DiscoveryMessageRow.project_id == project_id)
        position = len(session.exec(statement).all())
        for item in items:
            message = item["message"]
            row = DiscoveryMessageRow(
                id=message["id"],
                project_id=project_id,
                position=position,
                question_key=item.get("question_key"),
                prompt_version=item.get("prompt_version"),
                data=json.dumps(message, ensure_ascii=False),
                created_at=message["createdAt"],
            )
            session.add(row)
            position = position + 1
        session.commit()


def get_interview(project_id):
    with get_session() as session:
        row = session.get(DiscoveryInterviewRow, project_id)
        if row is None:
            return None
        return {
            "locale": row.locale,
            "user_turns": row.user_turns,
            "finished": row.finished,
            "project": json.loads(row.project_context),
            "updated_at": row.updated_at,
        }


def list_interviews():
    with get_session() as session:
        rows = session.exec(select(DiscoveryInterviewRow)).all()
        result = []
        for row in rows:
            result.append(
                {"project_id": row.project_id, "finished": row.finished, "updated_at": row.updated_at}
            )
        return result


def save_interview(project_id, locale, user_turns, finished, project, updated_at):
    with get_session() as session:
        row = session.get(DiscoveryInterviewRow, project_id)
        if row is None:
            row = DiscoveryInterviewRow(project_id=project_id)
        row.locale = locale
        row.user_turns = user_turns
        row.finished = finished
        row.project_context = json.dumps(project, ensure_ascii=False)
        row.updated_at = updated_at
        session.add(row)
        session.commit()


def list_problem_rows(project_id):
    with get_session() as session:
        statement = (
            select(DiscoveryProblemRow)
            .where(DiscoveryProblemRow.project_id == project_id)
            .order_by(DiscoveryProblemRow.version)
        )
        rows = session.exec(statement).all()
        result = []
        for row in rows:
            result.append(
                {
                    "data": json.loads(row.data),
                    "updated_at": row.updated_at,
                    "approval_request_id": row.approval_request_id,
                }
            )
        return result


def save_problem_row(problem, updated_at):
    row_id = problem["projectId"] + "_v" + str(problem["version"])
    with get_session() as session:
        row = session.get(DiscoveryProblemRow, row_id)
        if row is None:
            row = DiscoveryProblemRow(
                id=row_id,
                project_id=problem["projectId"],
                version=problem["version"],
                status=problem["status"],
                data="{}",
                updated_at=updated_at,
            )
        row.status = problem["status"]
        row.data = json.dumps(problem, ensure_ascii=False)
        row.updated_at = updated_at
        session.add(row)
        session.commit()


def set_approval_request(project_id, version, request_id):
    with get_session() as session:
        row = session.get(DiscoveryProblemRow, project_id + "_v" + str(version))
        if row is None:
            return
        row.approval_request_id = request_id
        session.add(row)
        session.commit()


def get_feasibility(project_id, locale):
    with get_session() as session:
        row = session.get(DiscoveryFeasibilityRow, project_id + "_" + locale)
        if row is None:
            return None
        return {"cache_key": row.cache_key, "data": json.loads(row.data), "created_at": row.created_at}


def save_feasibility(project_id, locale, cache_key, data, created_at):
    with get_session() as session:
        row = session.get(DiscoveryFeasibilityRow, project_id + "_" + locale)
        if row is None:
            row = DiscoveryFeasibilityRow(
                id=project_id + "_" + locale,
                project_id=project_id,
                locale=locale,
                cache_key=cache_key,
                data="{}",
                created_at=created_at,
            )
        row.cache_key = cache_key
        row.data = json.dumps(data, ensure_ascii=False)
        row.created_at = created_at
        session.add(row)
        session.commit()


def get_report(project_id, locale):
    with get_session() as session:
        row = session.get(DiscoveryReportRow, project_id + "_" + locale)
        if row is None:
            return None
        return {
            "report": json.loads(row.report),
            "evidence": json.loads(row.evidence),
            "grounding": json.loads(row.grounding),
            "problem_version": row.problem_version,
            "created_at": row.created_at,
        }


def save_report(project_id, locale, report, evidence, grounding, problem_version, created_at):
    with get_session() as session:
        row = session.get(DiscoveryReportRow, project_id + "_" + locale)
        if row is None:
            row = DiscoveryReportRow(
                id=project_id + "_" + locale,
                project_id=project_id,
                locale=locale,
                report="{}",
                evidence="[]",
                grounding="{}",
                created_at=created_at,
            )
        row.report = json.dumps(report, ensure_ascii=False)
        row.evidence = json.dumps(evidence, ensure_ascii=False)
        row.grounding = json.dumps(grounding, ensure_ascii=False)
        row.problem_version = problem_version
        row.created_at = created_at
        session.add(row)
        session.commit()
    return report


def list_reports():
    with get_session() as session:
        rows = session.exec(select(DiscoveryReportRow)).all()
        result = []
        for row in rows:
            result.append(
                {"project_id": row.project_id, "locale": row.locale, "report": json.loads(row.report)}
            )
        return result
