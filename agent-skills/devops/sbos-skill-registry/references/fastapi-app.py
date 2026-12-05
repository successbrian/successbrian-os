# FastAPI Application for SBOS Skill Registry

```python
# /opt/skill-registry/app/main.py
from fastapi import FastAPI, HTTPException, Query, Path, UploadFile, File
from fastapi.responses import JSONResponse, FileResponse
from pydantic import BaseModel
from typing import List, Optional
import sqlite3
import json
import os
from pathlib import Path as PathLib
import uvicorn

app = FastAPI(title="SBOS Skill Registry", version="1.0.0")

DB_PATH = "/var/lib/skill-registry/skills.db"
FILES_DIR = "/var/lib/skill-registry/files"

os.makedirs(FILES_DIR, exist_ok=True)

def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS skills (
            name TEXT PRIMARY KEY,
            version TEXT,
            description TEXT,
            category TEXT,
            tags TEXT,
            author TEXT,
            license TEXT,
            homepage TEXT,
            related_skills TEXT,
            skill_md TEXT,
            created_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP,
            published_by TEXT
        )
    """)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS skill_files (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            skill_name TEXT REFERENCES skills(name),
            path TEXT,
            content TEXT,
            is_binary INTEGER DEFAULT 0,
            UNIQUE (skill_name, path)
        )
    """)
    conn.execute("CREATE INDEX IF NOT EXISTS idx_skills_category ON skills(category)")
    conn.commit()
    conn.close()

init_db()

# Pydantic models
class SkillCreate(BaseModel):
    name: str
    version: str = "1.0.0"
    description: str
    category: str
    tags: List[str] = []
    author: str = "Altair"
    license: str = "MIT"
    homepage: str = ""
    related_skills: List[str] = []
    skill_md: str
    published_by: str

class SkillUpdate(BaseModel):
    version: Optional[str] = None
    description: Optional[str] = None
    category: Optional[str] = None
    tags: Optional[List[str]] = None
    author: Optional[str] = None
    license: Optional[str] = None
    homepage: Optional[str] = None
    related_skills: Optional[List[str]] = None
    skill_md: Optional[str] = None
    published_by: Optional[str] = None

class SkillResponse(BaseModel):
    name: str
    version: str
    description: str
    category: str
    tags: List[str]
    author: str
    license: str
    homepage: str
    related_skills: List[str]
    created_at: str
    updated_at: str
    published_by: str

# Endpoints
@app.get("/api/skills", response_model=List[SkillResponse])
async def list_skills(
    category: Optional[str] = Query(None),
    tag: Optional[str] = Query(None),
    limit: int = Query(100, le=500),
    offset: int = Query(0, ge=0)
):
    conn = get_db()
    query = "SELECT * FROM skills WHERE 1=1"
    params = []
    if category:
        query += " AND category = ?"
        params.append(category)
    if tag:
        query += " AND tags LIKE ?"
        params.append(f"%{tag}%")
    query += " ORDER BY updated_at DESC LIMIT ? OFFSET ?"
    params.extend([limit, offset])
    
    rows = conn.execute(query, params).fetchall()
    conn.close()
    
    return [
        SkillResponse(
            name=r["name"],
            version=r["version"],
            description=r["description"],
            category=r["category"],
            tags=json.loads(r["tags"]) if r["tags"] else [],
            author=r["author"],
            license=r["license"],
            homepage=r["homepage"],
            related_skills=json.loads(r["related_skills"]) if r["related_skills"] else [],
            created_at=r["created_at"],
            updated_at=r["updated_at"],
            published_by=r["published_by"]
        )
        for r in rows
    ]

@app.get("/api/skills/{name}")
async def get_skill(name: str = Path(...)):
    conn = get_db()
    row = conn.execute("SELECT * FROM skills WHERE name = ?", (name,)).fetchone()
    conn.close()
    
    if not row:
        raise HTTPException(404, "Skill not found")
    
    return {
        "name": row["name"],
        "version": row["version"],
        "description": row["description"],
        "category": row["category"],
        "tags": json.loads(row["tags"]) if row["tags"] else [],
        "author": row["author"],
        "license": row["license"],
        "homepage": row["homepage"],
        "related_skills": json.loads(row["related_skills"]) if row["related_skills"] else [],
        "skill_md": row["skill_md"],
        "created_at": row["created_at"],
        "updated_at": row["updated_at"],
        "published_by": row["published_by"]
    }

@app.post("/api/skills", response_model=SkillResponse)
async def create_skill(skill: SkillCreate):
    conn = get_db()
    try:
        conn.execute("""
            INSERT INTO skills (name, version, description, category, tags, author, license,
                              homepage, related_skills, skill_md, published_by)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            skill.name, skill.version, skill.description, skill.category,
            json.dumps(skill.tags), skill.author, skill.license,
            skill.homepage, json.dumps(skill.related_skills), skill.skill_md,
            skill.published_by
        ))
        conn.commit()
    except sqlite3.IntegrityError:
        raise HTTPException(409, "Skill already exists")
    finally:
        conn.close()
    
    return await get_skill(skill.name)

@app.patch("/api/skills/{name}", response_model=SkillResponse)
async def update_skill(name: str, update: SkillUpdate):
    conn = get_db()
    row = conn.execute("SELECT * FROM skills WHERE name = ?", (name,)).fetchone()
    if not row:
        conn.close()
        raise HTTPException(404, "Skill not found")
    
    # Build dynamic update
    fields = []
    params = []
    for field, value in update.dict(exclude_unset=True).items():
        if field in ["tags", "related_skills"] and value is not None:
            value = json.dumps(value)
        fields.append(f"{field} = ?")
        params.append(value)
    
    if not fields:
        conn.close()
        return await get_skill(name)
    
    fields.append("updated_at = CURRENT_TIMESTAMP")
    params.append(name)
    
    conn.execute(f"UPDATE skills SET {', '.join(fields)} WHERE name = ?", params)
    conn.commit()
    conn.close()
    
    return await get_skill(name)

@app.get("/api/skills/{name}/files/{file_path:path}")
async def get_skill_file(name: str, file_path: str):
    conn = get_db()
    row = conn.execute(
        "SELECT content, is_binary FROM skill_files WHERE skill_name = ? AND path = ?",
        (name, file_path)
    ).fetchone()
    conn.close()
    
    if not row:
        raise HTTPException(404, "File not found")
    
    if row["is_binary"]:
        # Serve from filesystem
        file_path_full = os.path.join(FILES_DIR, name, file_path)
        if os.path.exists(file_path_full):
            return FileResponse(file_path_full)
        raise HTTPException(404, "Binary file not found on disk")
    
    return JSONResponse(content={"path": file_path, "content": row["content"]})

@app.post("/api/skills/{name}/files/{file_path:path}")
async def upload_skill_file(name: str, file_path: str, file: UploadFile = File(...)):
    conn = get_db()
    # Verify skill exists
    skill = conn.execute("SELECT 1 FROM skills WHERE name = ?", (name,)).fetchone()
    if not skill:
        conn.close()
        raise HTTPException(404, "Skill not found")
    
    content = await file.read()
    is_binary = not file.content_type or not file.content_type.startswith("text/")
    
    if is_binary:
        # Save to filesystem
        dest_dir = os.path.join(FILES_DIR, name)
        os.makedirs(dest_dir, exist_ok=True)
        dest_path = os.path.join(dest_dir, file_path)
        os.makedirs(os.path.dirname(dest_path), exist_ok=True)
        with open(dest_path, "wb") as f:
            f.write(content)
        content_for_db = ""
    else:
        content_for_db = content.decode("utf-8")
    
    conn.execute("""
        INSERT OR REPLACE INTO skill_files (skill_name, path, content, is_binary)
        VALUES (?, ?, ?, ?)
    """, (name, file_path, content_for_db, int(is_binary)))
    conn.commit()
    conn.close()
    
    return {"status": "uploaded", "path": file_path, "is_binary": is_binary}

@app.get("/api/search")
async def search_skills(q: str = Query(..., min_length=1), limit: int = Query(20, le=100)):
    conn = get_db()
    # Simple FTS-like search
    query = """
        SELECT * FROM skills 
        WHERE name LIKE ? OR description LIKE ? OR skill_md LIKE ? OR tags LIKE ?
        ORDER BY updated_at DESC LIMIT ?
    """
    pattern = f"%{q}%"
    rows = conn.execute(query, (pattern, pattern, pattern, pattern, limit)).fetchall()
    conn.close()
    
    return [
        {
            "name": r["name"],
            "description": r["description"],
            "category": r["category"],
            "tags": json.loads(r["tags"]) if r["tags"] else [],
            "score": 1.0  # placeholder
        }
        for r in rows
    ]

@app.get("/health")
async def health():
    return {"status": "healthy", "service": "sbos-skill-registry"}

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8080)
```