"""Pydantic schemas for request/response validation."""
from pydantic import BaseModel, ConfigDict
from typing import List, Optional, Any, Literal


# --- Researcher Schemas ---
class ResearcherBase(BaseModel):
    name: str
    email: str


class ResearcherCreate(ResearcherBase):
    pass

class ResearcherUpdate(BaseModel):
    name: Optional[str] = None
    email: Optional[str] = None

class ResearcherSchema(ResearcherBase):
    id: int
    model_config = ConfigDict(from_attributes=True)


# --- Knowledge Artifact Schemas ---
class KnowledgeArtifactBase(BaseModel):
    type: str
    title: str
    content: Optional[str] = None
    status: Optional[str] = "Suggestion"
    tags: Optional[str] = None
    notes: Optional[str] = None
    external_link: Optional[str] = None
    is_bookmarked: Optional[bool] = False
    chat_history: Optional[Any] = None


class KnowledgeArtifactCreate(KnowledgeArtifactBase):
    knowledge_source_id: int

class KnowledgeArtifactUpdate(BaseModel):
    title: Optional[str] = None
    content: Optional[str] = None
    status: Optional[Literal["Suggestion", "Final"]] = "Suggestion"
    tags: Optional[str] = None
    notes: Optional[str] = None
    external_link: Optional[str] = None
    is_bookmarked: Optional[bool] = None
    
class KnowledgeArtifactSchema(KnowledgeArtifactBase):
    id: int
    knowledge_source_id: int
    model_config = ConfigDict(from_attributes=True)


# --- Knowledge Source Schemas ---
class KnowledgeSourceBase(BaseModel):
    
    source_metadata: Optional[Any] = None
    raw_text: Optional[str] = None
    trustworthiness: Optional[int] = 1
    engineer_notes: Optional[str] = None
    path: Optional[str] = None
    relevance_score: Optional[float] = 0.0
    is_favourite: Optional[bool] = False


class KnowledgeSourceCreate(KnowledgeSourceBase):
    project_id: int
    trustworthiness: Optional[int] = 1
    relevance_score: Optional[float] = 0.0

class KnowledgeSourceUpdate(BaseModel):
    trustworthiness: Optional[int] = None
    engineer_notes: Optional[str] = None
    is_favourite: Optional[bool] = False

class KnowledgeSourceDownload(BaseModel):
    """Schema for downloading a paper and creating a knowledge source."""
    url: str
    source_metadata: Optional[Any] = None
    trustworthiness: Optional[int] = 1


class KnowledgeSourceSchema(KnowledgeSourceBase):
    id: int
    project_id: int
    artifacts: List[KnowledgeArtifactSchema] = []
    model_config = ConfigDict(from_attributes=True)


class KnowledgeSourceBriefSchema(KnowledgeSourceBase):
    """Brief schema without nested artifacts to avoid circular refs."""
    id: int
    model_config = ConfigDict(from_attributes=True)


# --- Project Schemas ---
class ProjectBase(BaseModel):
    name: str
    ml_project_definition: Optional[str] = None
    tags: Optional[str] = None


class ProjectCreate(ProjectBase):
    pass

class ProjectUpdate(BaseModel):
    name: Optional[str] = None
    ml_project_definition: Optional[str] = None
    tags: Optional[str] = None

class ProjectSchema(ProjectBase):
    id: int
    researchers: List[ResearcherSchema] = []
    knowledge_sources: List[KnowledgeSourceBriefSchema] = []
    model_config = ConfigDict(from_attributes=True)
