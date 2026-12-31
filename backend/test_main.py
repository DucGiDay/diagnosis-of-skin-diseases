"""Chạy: python -m pytest"""
import io
import os
import tempfile

os.environ["DATA_DIR"] = tempfile.mkdtemp()  # không đụng vào dữ liệu thật

import httpx
import numpy as np
from fastapi.testclient import TestClient
from PIL import Image

import accounts
import database
import images
import model
from main import app


def new_user(name):
    client = TestClient(app)
    response = client.post("/api/signup", json={"username": name, "password": "matkhau123"})
    assert response.status_code == 200
    return client


def upload(client, color="brown", lesion_id=None):
    buffer = io.BytesIO()
    Image.new("RGB", (300, 200), color).save(buffer, "PNG")
    return client.post("/api/predictions", files={"file": ("da.png", buffer.getvalue())},
                       data={"lesion_id": lesion_id} if lesion_id else None)


def test_login():
    new_user("lan")
    client = TestClient(app)
    assert client.get("/api/me").status_code == 401
    assert client.post("/api/login", json={"username": "lan", "password": "sai"}).status_code == 401
    assert client.post("/api/login", json={"username": "Lan", "password": "matkhau123"}).status_code == 200
    assert client.get("/api/me").json() == {"username": "lan", "role": "user"}
    client.post("/api/logout")
    assert client.get("/api/me").status_code == 401


def test_signup_rejects_bad_input():
    new_user("minh")
    client = TestClient(app)
    for username, password, status in [
        ("ab", "matkhau123", 400),
        ("hoa", "ngan", 400),
        ("hoa", "ậ" * 30, 400),
        ("MINH", "matkhau123", 409),
    ]:
        response = client.post("/api/signup", json={"username": username, "password": password})
        assert response.status_code == status


def test_predict_save_and_delete():
    client = new_user("tuan")
    first, second = upload(client).json(), upload(client).json()
    assert first["probabilities"] == second["probabilities"]  # cùng ảnh, cùng kết quả
    assert abs(sum(p["value"] for p in first["probabilities"]) - 1) < 1e-6
    assert len(client.get("/api/predictions").json()) == 2
    assert client.get(first["image_url"]).headers["content-type"] == "image/jpeg"

    files_before = len(list(database.IMAGE_DIR.iterdir()))
    client.delete(f"/api/predictions/{first['id']}")
    assert client.get(f"/api/predictions/{first['id']}").status_code == 404
    assert len(list(database.IMAGE_DIR.iterdir())) == files_before - 1


def test_images_on_supabase(monkeypatch):
    """Thay Supabase bằng một dict để kiểm tra lưu, đọc, xóa mà không cần mạng."""
    bucket = {}

    def fake_supabase(method, url, headers, timeout, content=None, json=None):
        assert headers["apikey"] == "khoa-thu"
        name = url.removeprefix("https://thu.supabase.co/storage/v1/object/skin-images").strip("/")
        if method == "POST":
            bucket[name] = content
        elif method == "DELETE":
            for prefix in json["prefixes"]:
                bucket.pop(prefix, None)
        return httpx.Response(200, content=bucket.get(name), request=httpx.Request(method, url))

    monkeypatch.setattr(images, "SUPABASE_URL", "https://thu.supabase.co")
    monkeypatch.setattr(images, "SUPABASE_KEY", "khoa-thu")
    monkeypatch.setattr(images.httpx, "request", fake_supabase)
    monkeypatch.setattr(model, "predict", lambda image: {label: float(label == "nevus") for label in model.LABELS})
    client = new_user("dammay")
    files_before = len(list(database.IMAGE_DIR.iterdir()))
    result = upload(client).json()
    url = f"/api/predictions/{result['id']}"
    assert len(bucket) == 1 and len(list(database.IMAGE_DIR.iterdir())) == files_before
    assert client.get(url + "/image").content == list(bucket.values())[0]
    assert client.get(url + "/pdf").content[:4] == b"%PDF"

    # Mất kết nối thì báo lỗi rõ ràng và không mất kết quả.
    def offline(*args, **options):
        raise httpx.ConnectError("mất mạng")
    monkeypatch.setattr(images.httpx, "request", offline)
    assert client.delete(url).status_code == 502
    assert client.get(url).status_code == 200

    monkeypatch.setattr(images.httpx, "request", fake_supabase)
    assert client.delete(url).status_code == 200
    assert bucket == {}


def test_cannot_touch_other_users_data():
    owner, stranger = new_user("chu"), new_user("nguoila")
    url = f"/api/predictions/{upload(owner).json()['id']}"
    assert stranger.get(url).status_code == 404
    assert stranger.get(url + "/image").status_code == 404
    assert stranger.delete(url).status_code == 404
    assert stranger.get("/api/predictions").json() == []
    assert TestClient(app).get(url + "/image").status_code == 401
    assert owner.get(url).status_code == 200


def test_rejects_bad_files():
    client = new_user("hung")
    assert client.post("/api/predictions", files={"file": ("a.jpg", b"khong phai anh")}).status_code == 400
    assert client.post("/api/predictions", files={"file": ("a.jpg", b"0" * (10 * 1024 * 1024 + 1))}).status_code == 413
    assert upload(TestClient(app)).status_code == 401


def new_admin(name):
    accounts.create_user(database.connect(), name, "matkhau123", role="admin")
    client = TestClient(app)
    client.post("/api/login", json={"username": name, "password": "matkhau123"})
    return client


def force_label(monkeypatch, label):
    """Bắt model trả về đúng nhãn cần thử."""
    monkeypatch.setattr(model, "predict", lambda image: {k: float(k == label) for k in model.LABELS})


def test_lesion_flow(monkeypatch):
    force_label(monkeypatch, "nevus")
    client = new_user("mai")
    assert client.post("/api/lesions", json={"name": " ", "body_part": "Lưng"}).status_code == 400
    assert client.post("/api/lesions", json={"name": "Nốt", "body_part": "Sao Hỏa"}).status_code == 400
    lesion = client.post("/api/lesions", json={"name": "Nốt ở vai", "body_part": "Lưng"}).json()
    url = f"/api/lesions/{lesion['id']}"
    assert client.get("/api/lesions").json()[0]["image_count"] == 0
    assert client.get(url + "/pdf").status_code == 400

    # Gắn kết quả cũ, rồi tải thẳng ảnh mới vào vết da.
    old = upload(client).json()
    attached = client.put(f"/api/predictions/{old['id']}/lesion", json={"lesion_id": lesion["id"]}).json()
    assert attached["lesion_name"] == "Nốt ở vai"
    new = upload(client, "tan", lesion["id"]).json()
    upload(client)  # ảnh không thuộc vết da nào
    assert [p["id"] for p in client.get(f"/api/predictions?lesion_id={lesion['id']}").json()] == [new["id"], old["id"]]
    listed = client.get("/api/lesions").json()[0]
    assert listed["image_count"] == 2 and listed["image_url"] == new["image_url"]

    # Đổi tên, bỏ gắn, xóa vết da thì kết quả vẫn còn trong lịch sử.
    client.put(url, json={"name": "Tên mới", "body_part": "Cổ"})
    assert client.get(f"/api/predictions/{new['id']}").json()["lesion_name"] == "Tên mới"
    client.put(f"/api/predictions/{old['id']}/lesion", json={"lesion_id": None})
    assert client.get("/api/lesions").json()[0]["image_count"] == 1
    client.delete(url)
    assert client.get(url).status_code == 404
    assert client.get(f"/api/predictions/{new['id']}").json()["lesion_id"] is None


def test_cannot_touch_other_users_lesion(monkeypatch):
    force_label(monkeypatch, "nevus")
    owner, stranger = new_user("chu2"), new_user("nguoila2")
    lesion_id = owner.post("/api/lesions", json={"name": "A", "body_part": "Cổ"}).json()["id"]
    owner_result = upload(owner, "tan", lesion_id).json()
    mine = upload(stranger).json()
    url = f"/api/lesions/{lesion_id}"
    assert stranger.get(url).status_code == 404
    assert stranger.put(url, json={"name": "B", "body_part": "Cổ"}).status_code == 404
    assert stranger.delete(url).status_code == 404
    assert stranger.get(url + "/pdf").status_code == 404
    assert stranger.get(f"/api/predictions/{owner_result['id']}/pdf").status_code == 404
    assert stranger.get(f"/api/predictions?lesion_id={lesion_id}").json() == []
    assert stranger.put(f"/api/predictions/{mine['id']}/lesion", json={"lesion_id": lesion_id}).status_code == 404
    assert upload(stranger, "tan", lesion_id).status_code == 404


def test_pdf(monkeypatch):
    client = new_user("hanh")
    lesion_id = client.post("/api/lesions", json={"name": "Nốt 🙂", "body_part": "Lưng"}).json()["id"]
    for label in ("nevus", "melanoma", "healthy"):
        force_label(monkeypatch, label)
        result = upload(client, "tan", lesion_id).json()
        response = client.get(f"/api/predictions/{result['id']}/pdf")
        assert response.headers["content-type"] == "application/pdf" and response.content[:4] == b"%PDF"
    assert client.get(f"/api/lesions/{lesion_id}/pdf").content[:4] == b"%PDF"


def test_model_output_matches_labels(monkeypatch):
    class FakeSession:
        def run(self, _, inputs):
            assert inputs["image"].shape == (1, 3, 224, 224)
            return [np.eye(10, dtype=np.float32)[[2]]]  # vị trí 2 trong notebook train

    monkeypatch.setattr(model, "session", FakeSession())
    assert set(model.MODEL_OUTPUTS) == set(model.LABELS)
    for size in [(300, 200), (200, 300), (100, 100)]:
        scores = model.predict(Image.new("RGB", size))
        assert max(scores, key=scores.get) == "basal cell carcinoma"


def test_warns_when_cancer_is_not_top_label(monkeypatch):
    client = new_user("canhbao")
    for label, melanoma, carcinoma, warned in [
        ("nevus", 0.15, 0.15, True),  # từng nhãn thấp nhưng tổng đáng kể
        ("nevus", 0.05, 0.05, False),
        ("healthy", 0.3, 0.0, True),
        ("invalid", 0.3, 0.0, True),
        ("actinic keratosis", 0.3, 0.0, True),
    ]:
        scores = dict.fromkeys(model.LABELS, 0.0)
        scores.update({"melanoma": melanoma, "basal cell carcinoma": carcinoma,
                       label: 1 - melanoma - carcinoma})
        monkeypatch.setattr(model, "predict", lambda image: scores)
        result = upload(client).json()
        assert result["label"] == label
        assert result["see_doctor"] == warned
        assert ("khả năng ung thư da" in result["advice"]) == warned
        if label != "invalid":
            assert client.get(f"/api/predictions/{result['id']}/pdf").content[:4] == b"%PDF"


def test_invalid_image_has_no_pdf_and_no_lesion(monkeypatch):
    force_label(monkeypatch, "invalid")
    client = new_user("nam")
    lesion_id = client.post("/api/lesions", json={"name": "A", "body_part": "Cổ"}).json()["id"]
    result = upload(client, "blue", lesion_id).json()
    assert result["lesion_id"] is None
    assert client.get(f"/api/predictions/{result['id']}/pdf").status_code == 400
    assert client.put(f"/api/predictions/{result['id']}/lesion", json={"lesion_id": lesion_id}).status_code == 400


def test_admin():
    admin, user = new_admin("quantri"), new_user("thuong")
    upload(user)
    for path in ("/api/admin/users", "/api/admin/stats"):
        assert user.get(path).status_code == 403
        assert TestClient(app).get(path).status_code == 401

    users = admin.get("/api/admin/users").json()
    assert "quantri" not in [u["username"] for u in users]
    assert set(users[0]) == {"id", "username", "created_at", "locked"}
    stats = admin.get("/api/admin/stats").json()
    assert stats["total_users"] == len(users)
    assert sum(d["count"] for d in stats["by_day"]) == stats["total_predictions"] > 0

    # Khóa thì phiên đang mở cũng mất quyền ngay.
    user_id = next(u["id"] for u in users if u["username"] == "thuong")
    admin.put(f"/api/admin/users/{user_id}/locked", json={"locked": True})
    assert user.get("/api/predictions").status_code == 403
    assert user.post("/api/login", json={"username": "thuong", "password": "matkhau123"}).status_code == 403
    admin.put(f"/api/admin/users/{user_id}/locked", json={"locked": False})
    assert user.get("/api/predictions").status_code == 200


def test_articles():
    admin, user, guest = new_admin("bientap"), new_user("docgia"), TestClient(app)
    article = {"title": "Tiêu đề", "content": "Nội dung", "source": "Nguồn"}
    assert user.post("/api/articles", json=article).status_code == 403
    assert guest.post("/api/articles", json=article).status_code == 401
    assert admin.post("/api/articles", json={**article, "source": " "}).status_code == 400
    url = f"/api/articles/{admin.post('/api/articles', json=article).json()['id']}"
    assert guest.get(url).json()["content"] == "Nội dung"
    assert user.put(url, json=article).status_code == 403
    assert user.delete(url).status_code == 403
    assert admin.put(url, json={**article, "title": "Mới"}).json()["title"] == "Mới"
    assert guest.get("/api/articles").json()[0]["title"] == "Mới"
    admin.delete(url)
    assert guest.get(url).status_code == 404
    assert admin.put(url, json=article).status_code == 404
