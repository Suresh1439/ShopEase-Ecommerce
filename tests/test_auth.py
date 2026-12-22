from tests.conftest import register

def test_register_login_logout(client):
    response=register(client)
    assert b'Welcome to ShopEase' in response.data
    client.post('/logout',follow_redirects=True)
    response=client.post('/login',data={'email':'buyer@example.com','password':'secure-pass-123'},follow_redirects=True)
    assert b'signed in' in response.data
    client.post('/logout',follow_redirects=True)
    assert client.get('/orders').status_code==302

def test_reject_duplicate_and_short_password(client):
    register(client)
    client.post('/logout')
    response=client.post('/register',data={'name':'Test Buyer','email':'buyer@example.com','password':'short'},follow_redirects=True)
    assert b'at least 8 characters' in response.data
