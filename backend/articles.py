"""Bài kiến thức về bệnh. Ai cũng đọc được, chỉ admin được viết."""
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

from accounts import current_admin
from database import get_db, now

router = APIRouter(prefix="/api/articles")


class Article(BaseModel):
    title: str
    content: str
    source: str


def check_article(article: Article):
    values = (article.title.strip(), article.content.strip(), article.source.strip())
    if not all(values):
        raise HTTPException(400, "Bài viết cần có tiêu đề, nội dung và nguồn tham khảo.")
    return values


@router.get("")
def list_articles(db=Depends(get_db)):
    rows = db.execute("SELECT id, title, updated_at FROM articles ORDER BY updated_at DESC")
    return [dict(row) for row in rows]


@router.get("/{article_id}")
def get_article(article_id: int, db=Depends(get_db)):
    row = db.execute("SELECT * FROM articles WHERE id = ?", (article_id,)).fetchone()
    if row is None:
        raise HTTPException(404, "Không tìm thấy bài viết này.")
    return dict(row)


@router.post("", dependencies=[Depends(current_admin)])
def create_article(values=Depends(check_article), db=Depends(get_db)):
    cursor = db.execute(
        "INSERT INTO articles (title, content, source, updated_at) VALUES (?, ?, ?, ?)",
        (*values, now()),
    )
    db.commit()
    return get_article(cursor.lastrowid, db)


@router.put("/{article_id}", dependencies=[Depends(current_admin)])
def update_article(article_id: int, values=Depends(check_article), db=Depends(get_db)):
    db.execute(
        "UPDATE articles SET title = ?, content = ?, source = ?, updated_at = ? WHERE id = ?",
        (*values, now(), article_id),
    )
    db.commit()
    return get_article(article_id, db)


@router.delete("/{article_id}", dependencies=[Depends(current_admin)])
def delete_article(article_id: int, db=Depends(get_db)):
    get_article(article_id, db)
    db.execute("DELETE FROM articles WHERE id = ?", (article_id,))
    db.commit()
    return {"ok": True}
