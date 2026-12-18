from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
from app.main import app
from app.database import Base, get_db

test_engine=create_engine("sqlite://",connect_args={"check_same_thread":False},poolclass=StaticPool)
TestingSession=sessionmaker(bind=test_engine,autoflush=False,autocommit=False)
def override_get_db():
    Base.metadata.create_all(bind=test_engine)
    db=TestingSession()
    try: yield db
    finally: db.close()
app.dependency_overrides[get_db]=override_get_db

def test_crud_and_stats():
    with TestClient(app) as client:
        created=client.post("/api/tasks",json={"title":"Тестовая задача","description":"Проверка","priority":"high"})
        assert created.status_code==201
        task=created.json()
        assert client.get("/api/tasks").json()[0]["id"]==task["id"]
        assert client.get("/api/stats").json()=={"total":1,"completed":0,"pending":1}
        updated=client.put(f"/api/tasks/{task['id']}",json={**task,"completed":True})
        assert updated.status_code==200 and updated.json()["completed"] is True
        assert client.get("/api/tasks?completed=true").json()[0]["id"]==task["id"]
        assert client.delete(f"/api/tasks/{task['id']}").status_code==204
        assert client.get("/api/tasks").json()==[]

def test_validation_and_not_found():
    with TestClient(app) as client:
        assert client.post("/api/tasks",json={"title":"   "}).status_code==422
        assert client.put("/api/tasks/999",json={"title":"X","description":"","priority":"low","completed":False}).status_code==404
