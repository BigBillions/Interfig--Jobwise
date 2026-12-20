import os, sys, tempfile, pytest
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

@pytest.fixture(scope="session")
def appmod():
    d = tempfile.mkdtemp()
    os.environ.update(DATABASE_URL=f"sqlite:///{d}/test.db", ADMIN_EMAIL="admin@test.com", FLW_SECRET_KEY="k", FLW_WEBHOOK_HASH="h123", DEMO_MODE="1")
    import app as a
    a.app.config.update(TESTING=True, WTF_CSRF_ENABLED=False)
    return a

@pytest.fixture
def client(appmod): return appmod.app.test_client()

def register(c, email, country="NG"):
    return c.post("/register", data=dict(name="Test", email=email, password="longpassword1", country=country, agree="on"), follow_redirects=True)
