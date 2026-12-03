from typing import Optional

from sqlmodel import Field, SQLModel


class DiscoveryMessageRow(SQLModel, table=True):
    __tablename__ = "discovery_messages"
    id: str = Field(primary_key=True)
    project_id: str = Field(index=True)
    position: int
    question_key: Optional[str] = None
    prompt_version: Optional[str] = None
    data: str
    created_at: str


class DiscoveryProblemRow(SQLModel, table=True):
    __tablename__ = "discovery_problems"
    id: str = Field(primary_key=True)
    project_id: str = Field(index=True)
    version: int
    status: str
    data: str
    updated_at: str
    approval_request_id: Optional[str] = None


class DiscoveryInterviewRow(SQLModel, table=True):
    __tablename__ = "discovery_interviews"
    project_id: str = Field(primary_key=True)
    locale: str = "en"
    user_turns: int = 0
    finished: bool = False
    project_context: str = "{}"
    updated_at: str = ""


class DiscoveryFeasibilityRow(SQLModel, table=True):
    __tablename__ = "discovery_feasibility"
    id: str = Field(primary_key=True)
    project_id: str = Field(index=True)
    locale: str
    cache_key: str
    data: str
    created_at: str
