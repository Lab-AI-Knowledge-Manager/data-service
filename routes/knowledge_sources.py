"""Knowledge Source endpoints."""
import os
import shutil
import urllib.request
from urllib.parse import urlparse

from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session
from typing import List

from database import get_db
from models import KnowledgeSourceDB, ProjectDB
from schemas import (
    KnowledgeSourceSchema,
    KnowledgeSourceCreate,
    KnowledgeSourceUpdate,
    KnowledgeSourceDownload,
)

router = APIRouter(prefix="/knowledge-sources", tags=["knowledge-sources"])

@router.get("/", response_model=List[KnowledgeSourceSchema])
def read_knowledge_sources(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    """Get all knowledge sources."""
    sources = db.query(KnowledgeSourceDB).offset(skip).limit(limit).all()
    return sources


@router.get("/{ks_id}", response_model=KnowledgeSourceSchema)
def read_knowledge_source(ks_id: int, db: Session = Depends(get_db)):
    """Get a knowledge source by ID."""
    ks = db.query(KnowledgeSourceDB).filter(KnowledgeSourceDB.id == ks_id).first()
    if ks is None:
        raise HTTPException(status_code=404, detail="Knowledge source not found")
    return ks


@router.post("/", response_model=KnowledgeSourceSchema)
def create_knowledge_source(ks: KnowledgeSourceCreate, db: Session = Depends(get_db)):
    """Create a new knowledge source."""
    
    project = db.query(ProjectDB).filter(ProjectDB.id == ks.project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail=f"Project {ks.project_id} not found")
    
    db_ks = KnowledgeSourceDB(**ks.model_dump())
    db.add(db_ks)
    db.commit()
    db.refresh(db_ks)
    return db_ks


@router.patch("/{ks_id}", response_model=KnowledgeSourceSchema)
def update_knowledge_source(ks_id: int, ks_update: KnowledgeSourceUpdate, db: Session = Depends(get_db)):
    """Update a knowledge source"""
    db_ks = db.query(KnowledgeSourceDB).filter(KnowledgeSourceDB.id == ks_id).first()
    if db_ks is None:
        raise HTTPException(status_code=404, detail="Knowledge source not found")
    
    for key, value in ks_update.model_dump(exclude_unset=True).items():
        setattr(db_ks, key, value)
    
    db.commit()
    db.refresh(db_ks)
    return db_ks

@router.delete("/{ks_id}", response_model=dict)
def delete_knowledge_source(ks_id: int, db: Session = Depends(get_db)):
    """Delete a knowledge source by KSID (and its artifacts)"""
    db_ks = db.query(KnowledgeSourceDB).filter(KnowledgeSourceDB.id == ks_id).first()
    if db_ks is None:
        raise HTTPException(status_code=404, detail="Knowledge source not found")
    
    db.delete(db_ks)
    db.commit()

    return {"detail": f"Knowledge source {ks_id} (and its knowledge artifacts) deleted successfully"}


# Note: This endpoint uses /projects/ prefix but is here for logical grouping with KS operations
def download_paper_for_project(
    project_id: int, request: KnowledgeSourceDownload, db: Session = Depends(get_db)
):
    """Download a paper from URL and create a KnowledgeSource linked to the project."""
    # Verify project exists
    project = db.query(ProjectDB).filter(ProjectDB.id == project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")

    # Parse URL and generate filename
    parsed_url = urlparse(request.url)
    filename = os.path.basename(parsed_url.path)
    if not filename.lower().endswith('.pdf'):
        filename += '.pdf'
    
    # Sanitize filename
    filename = "".join([c for c in filename if c.isalpha() or c.isdigit() or c in (' ', '.', '_', '-')]).strip()
    if not filename:
        filename = "downloaded_paper.pdf"

    # Create save directory and path
    save_dir = f"papers/{project_id}"
    os.makedirs(save_dir, exist_ok=True)
    file_path = os.path.join(save_dir, filename)

    # Download the file
    try:
        req = urllib.request.Request(
            request.url, 
            headers={'User-Agent': 'Mozilla/5.0'}
        )
        with urllib.request.urlopen(req) as response, open(file_path, 'wb') as out_file:
            shutil.copyfileobj(response, out_file)
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Failed to download file: {str(e)}")

    # Create KnowledgeSource entry
    db_ks = KnowledgeSourceDB(
        path=file_path,
        source_metadata=request.source_metadata,
        trustworthiness=request.trustworthiness or 0.0,
        is_favourite=False
    )
    db.add(db_ks)
    db.commit()
    db.refresh(db_ks)

    # Link KnowledgeSource to project
    project.knowledge_sources.append(db_ks)
    db.commit()
    db.refresh(db_ks)

    return db_ks
