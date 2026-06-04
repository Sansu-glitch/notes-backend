from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from database import SessionLocal, engine
import models

models.Base.metadata.create_all(bind=engine)

app = FastAPI()

@app.get("/")
def home():
    return {"message":  "welecome to Notes Backend"}

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)

class NoteCreate(BaseModel):
    title: str
    content: str

@app.post("/notes/")
def create_note(note: NoteCreate):
    db = SessionLocal()

    new_note = models.Note(
        title=note.title,
        content=note.content
    )

    db.add(new_note)
    db.commit()
    db.refresh(new_note)
    db.close()

    return new_note

@app.get("/notes/")
def get_notes():
    db = SessionLocal()

    notes = db.query(models.Note).all()

    db.close()

    return notes

@app.get("/notes/{note_id}")
def get_note(note_id: int):
    db = SessionLocal()

    note = db.query(models.Note).filter(
        models.Note.id == note_id
    ).first()

    db.close()

    if not note:
        raise HTTPException(
            status_code=404,
            detail="Note not found"
        )
    return note

@app.put("/notes/{note_id}")
def update_note(note_id: int, updated_note: NoteCreate):
    db = SessionLocal()

    note = db.query(models.Note).filter(
        models.Note.id == note_id
    ).first()

    if not note:
        db.close()
        raise HTTPException(
            status_code=404,
            detail="Note not found"
        )

    note.title = updated_note.title
    note.content = updated_note.content

    db.commit()
    db.refresh(note)
    db.close()

    return note

@app.delete("/notes/{note_id}")
def delete_note(note_id: int):
    db = SessionLocal()

    note = db.query(models.Note).filter(
        models.Note.id == note_id
    ).first()

    if not note:
        db.close()
        raise HTTPException(
            status_code=404,
            detail="Note not found"
        )

    db.delete(note)
    db.commit()
    db.close()

    return {"detail": "Note deleted successfully"}

