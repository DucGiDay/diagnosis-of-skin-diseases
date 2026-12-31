"""Đăng các bài kiến thức trong thư mục articles/ lên web. Chạy: python add_articles.py

Mỗi file: dòng đầu là tiêu đề, sau dòng "Nguồn tham khảo" là danh sách nguồn.
"""
from pathlib import Path

from articles import Article, check_article, create_article
from database import connect

db = connect()
posted = {row["title"] for row in db.execute("SELECT title FROM articles")}

# Trang Kiến thức xếp bài mới nhất lên đầu, nên đăng ngược để bài số 1 nằm trên cùng.
for file in sorted(Path(__file__).parent.parent.glob("articles/*.txt"), reverse=True):
    title, text = file.read_text(encoding="utf-8").split("\n", 1)
    content, source = text.split("\nNguồn tham khảo\n")
    if title in posted:
        print("Đã có, bỏ qua:", title)
        continue
    create_article(check_article(Article(title=title, content=content, source=source)), db)
    print("Đã đăng:", title)
