import pytest
from app import create_app
from models import db, Category, Product

@pytest.fixture()
def app():
    app=create_app({'TESTING':True,'WTF_CSRF_ENABLED':False,'SQLALCHEMY_DATABASE_URI':'sqlite:///:memory:','SECRET_KEY':'test-key'})
    with app.app_context():
        db.create_all()
        category=Category(name='Audio',slug='audio'); db.session.add(category); db.session.flush()
        db.session.add(Product(name='Test Headphones',slug='test-headphones',description='Comfortable test headphones',price=2000,discount=10,stock=5,category_id=category.id))
        db.session.commit()
    yield app
    with app.app_context(): db.session.remove(); db.drop_all()

@pytest.fixture()
def client(app): return app.test_client()

@pytest.fixture()
def product(app):
    with app.app_context(): return Product.query.filter_by(slug='test-headphones').first().id

def register(client,email='buyer@example.com',password='secure-pass-123'):
    return client.post('/register',data={'name':'Test Buyer','email':email,'password':password},follow_redirects=True)

@pytest.fixture()
def signed_in(client):
    register(client)
    return client

@pytest.fixture()
def admin_client(app,client):
    from models import User
    with app.app_context():
        user=User(name='Administrator',email='admin@example.com',role='admin'); user.set_password('secure-admin-password'); db.session.add(user); db.session.commit()
    client.post('/login',data={'email':'admin@example.com','password':'secure-admin-password'})
    return client
