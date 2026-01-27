"""Researcher endpoints."""
from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from typing import List

from database import get_db
from models import ResearcherDB
from schemas import ResearcherSchema, ResearcherCreate, ResearcherUpdate

router = APIRouter(prefix="/researchers", tags=["researchers"])


@router.post("/", response_model=ResearcherSchema)
def create_researcher(researcher: ResearcherCreate, db: Session = Depends(get_db)):
    """Create a new researcher."""
    db_researcher = ResearcherDB(**researcher.model_dump())
    db.add(db_researcher)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=400, detail="Name or email has existed")

    db.commit()
    db.refresh(db_researcher)
    return db_researcher


@router.get("/", response_model=List[ResearcherSchema])
def read_researchers(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    """Get all researchers."""
    researchers = db.query(ResearcherDB).offset(skip).limit(limit).all()
    return researchers


@router.get("/{researcher_id}", response_model=ResearcherSchema)
def read_researcher(researcher_id: int, db: Session = Depends(get_db)):
    """Get a researcher by ID."""
    researcher = db.query(ResearcherDB).filter(ResearcherDB.id == researcher_id).first()
    if researcher is None:
        raise HTTPException(status_code=404, detail="Researcher not found")
    return researcher

@router.patch("/{researcher_id}", response_model=ResearcherSchema)
def update_researcher(researcher_id: int, researcher_new: ResearcherUpdate, db: Session = Depends(get_db)):
    """Update the researcher name and email, given the ID"""
    researcher = db.query(ResearcherDB).filter(ResearcherDB.id == researcher_id).first()
    if researcher is None:
        raise HTTPException(status_code=404, detail="Researcher not found")
    
    for key, value in researcher_new.model_dump(exclude_unset=True).items():
        setattr(researcher, key, value)
        
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=400, detail="Name or email has existed")

    db.refresh(researcher)

    return researcher

@router.delete("/{researcher_id}", response_model=dict)
def delete_reseacher(researcher_id: int, db: Session = Depends(get_db)):
    """Delete the researcher by ID"""
    researcher = db.query(ResearcherDB).filter(ResearcherDB.id == researcher_id).first()
    if not researcher : 
        raise HTTPException(status_code=404, detail="Researcher not found")
    
    db.delete(researcher)
    db.commit()
    return {"detail": f"Researcher {researcher_id} deleted successfully"}