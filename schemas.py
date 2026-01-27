"""Pydantic schemas for request/response validation."""
from pydantic import BaseModel, ConfigDict, field_validator
from typing import List, Optional, Any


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
    status: Optional[str] = "suggestion"
    tags: Optional[str] = None
    notes: Optional[str] = None
    external_link: Optional[str] = None
    is_bookmarked: Optional[bool] = False
    chat_history: Optional[Any] = None


class KnowledgeArtifactCreate(KnowledgeArtifactBase):
    knowledge_source_id: int


class KnowledgeArtifactUpdate(BaseModel):
    type: Optional[str] = None
    title: Optional[str] = None
    content: Optional[str] = None
    status: Optional[str] = None
    tags: Optional[str] = None
    notes: Optional[str] = None
    external_link: Optional[str] = None
    is_bookmarked: Optional[bool] = None
    chat_history: Optional[Any] = None


class KnowledgeArtifactSchema(KnowledgeArtifactBase):
    id: int
    knowledge_source_id: int
    model_config = ConfigDict(from_attributes=True)



# --- Knowledge Source Schemas ---
class KnowledgeSourceBase(BaseModel):
    path: str
    source_metadata: Optional[Any] = None
    raw_text: Optional[str] = None
    tags: Optional[str] = None
    trustworthiness: Optional[int] = None  # null=not evaluated, 1-3=rating
    trustworthiness_reason: Optional[str] = None
    is_favourite: Optional[bool] = False
    
    @field_validator('trustworthiness')
    @classmethod
    def validate_trustworthiness(cls, v):
        if v is not None and v not in (1, 2, 3):
            raise ValueError('trustworthiness must be null (not evaluated) or 1, 2, or 3')
        return v


class KnowledgeSourceCreate(KnowledgeSourceBase):
    pass

class KnowledgeSourceUpdate(BaseModel):
    tags: Optional[str] = None
    is_favourite: Optional[bool] = False

class KnowledgeSourceDownload(BaseModel):
    """Schema for downloading a paper and creating a knowledge source."""
    url: str
    source_metadata: Optional[Any] = None
    trustworthiness: Optional[int] = None  # null=not evaluated, 1-3=rating
    
    @field_validator('trustworthiness')
    @classmethod
    def validate_trustworthiness(cls, v):
        if v is not None and v not in (1, 2, 3):
            raise ValueError('trustworthiness must be null (not evaluated) or 1, 2, or 3')
        return v


class KnowledgeSourceSchema(KnowledgeSourceBase):
    id: int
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


# --- Search Schemas ---
class SearchQuery(BaseModel):
    query: str
    search_type: str  # "keyword" or "semantic"


class SearchResultItem(BaseModel):
    filename: str
    snippet: str
    type: str  # "Keyword Match" or "Semantic Match"
    score: Optional[float] = None


class SearchResponse(BaseModel):
    results: List[SearchResultItem]
