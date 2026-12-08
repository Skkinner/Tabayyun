import os

from sqlmodel import Session, SQLModel

from app.core.db import ProjectRow
from app.modules.discovery import core_bridge, stubs


class EnvSettings:
    @property
    def llm_mode(self):
        return os.getenv("LLM_MODE", "mock")


class GatewayResult:
    def __init__(self, output, prompt_version):
        self.output = output
        self.origin = "ai"
        self.prompt_version = prompt_version


def prompt_text(prompt):
    if isinstance(prompt, str):
        return prompt
    return prompt.text


def recorded_gateway(seen=None):
    def gateway(schema, prompt, images=(), *, module, route, effort="medium", user=None, **rest):
        text = prompt_text(prompt) + "\n\n---\n\n" + (user or "")
        if seen is not None:
            seen.append({"text": text, "module": module, "route": route, "effort": effort, "user": user})
        output = stubs.complete_structured(schema, text, route=route, effort=effort, module=module)
        return GatewayResult(output, "discovery/" + route + ".v1")

    return gateway


def store_core_project(project_id, demo):
    engine = core_bridge.get_engine()
    SQLModel.metadata.create_all(engine, tables=[ProjectRow.__table__])
    with Session(engine) as session:
        session.add(
            ProjectRow(
                id=project_id,
                name="Hajj ER demand",
                organization="Makkah Health Cluster",
                industry="Healthcare",
                initial_problem="Emergency rooms are overcrowded during Hajj",
                desired_outcome="Plan ER shifts",
                status="interviewing",
                current_stage="interview",
                stages={},
                demo=demo,
            )
        )
        session.commit()
