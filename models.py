"""SQLAlchemy ORM models for the data service."""
from sqlalchemy import Column, Integer, String, Float, Boolean, Text, ForeignKey, Table, JSON, CheckConstraint
from sqlalchemy.orm import relationship
from database import Base

# --- Junction Tables ---
project_researcher = Table(
    'project_researcher',
    Base.metadata,
    Column('project_id', Integer, ForeignKey('projects.id'), primary_key=True),
    Column('researcher_id', Integer, ForeignKey('researchers.id'), primary_key=True)
)

class ResearcherDB(Base):
    """Researcher table"""
    __tablename__ = "researchers"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, nullable=False, index=True)
    email = Column(String, unique=True, index=True)

    # Many-to-many relationship with projects
    projects = relationship("ProjectDB", secondary=project_researcher, back_populates="researchers")


class ProjectDB(Base):
    """Project table"""
    __tablename__ = "projects"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, nullable=False, index=True)
    ml_project_definition = Column(Text, nullable=True)
    tags = Column(String, nullable=True)  # Comma-separated tags from TF-IDF

    # Many-to-many relationship to researcher
    researchers = relationship("ResearcherDB", secondary=project_researcher, back_populates="projects")
    # One-to-many relationship to KS
    knowledge_sources = relationship("KnowledgeSourceDB", back_populates="project", cascade="all, delete-orphan")

class KnowledgeSourceDB(Base):
    """Knowledge Source table"""
    __tablename__ = "knowledge_sources"

    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id"), nullable=False)
    source_metadata = Column(JSON, nullable=True)  # JSON metadata
    raw_text = Column(Text, nullable=True)
    trustworthiness = Column(Integer, nullable=False)
    engineer_notes = Column(Text, index=True)
    path = Column(String, index=True)  # Path to the source file
    relevance_score = Column(Float, nullable=False, default=0.0)
    is_favourite = Column(Boolean, default=False)


    __table_args__ = (
        CheckConstraint("trustworthiness IN (1, 2, 3)",
                        name="trustworthiness_check"
        ),

        CheckConstraint("relevance_score BETWEEN 0 AND 100",
                        name="relevance_score_check"
        ),
    )

    # Many-to-one relationship to projects
    project = relationship("ProjectDB", back_populates="knowledge_sources")
    # One-to-many relationship to KA
    artifacts = relationship(
        "KnowledgeArtifactDB",
        back_populates="knowledge_source",
        cascade="all, delete-orphan"
    )


class KnowledgeArtifactDB(Base):
    """Knowledge Artifact table"""
    __tablename__ = "knowledge_artifacts"

    id = Column(Integer, primary_key=True, index=True)
    knowledge_source_id = Column(Integer, ForeignKey("knowledge_sources.id"), nullable=False)
    type = Column(String, nullable=False, index=True)
    title = Column(String, nullable=False, index=True)
    content = Column(Text, nullable=True)
    status = Column(String, nullable=False, default="Suggestion")
    tags = Column(String, nullable=True)  # Comma-separated tags
    notes = Column(Text, nullable=True)
    external_link = Column(String, nullable=True)
    is_bookmarked = Column(Boolean, default=False)
    relevance_score = Column(Float, nullable=False, default=0.0)
    chat_history = Column(JSON, nullable=True)

    __table_args__ = (
        CheckConstraint(
            "type IN ('Figure', 'Table', 'Algorithm', 'Definition', 'Technique')",
            name="type_check"
        ),
        CheckConstraint(
            "status IN ('Suggestion', 'Final')",
            name="status_check"
        ),
        CheckConstraint(
            "relevance_score BETWEEN 0 AND 100",
            name="relevance_score_check"
        ),
    )
    
    # Many-to-one relationship to KS
    knowledge_source = relationship("KnowledgeSourceDB", back_populates="artifacts")
