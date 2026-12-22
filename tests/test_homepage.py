def test_homepage_has_catalog_sections(client):
    response=client.get('/')
    assert response.status_code==200
    assert b'Trending products' in response.data
    assert b'Best-selling favourites' in response.data
    assert b'New arrivals' in response.data
    assert b'Why ShopEase?' in response.data

def test_homepage_and_catalog_render(client):
    assert client.get('/').status_code==200
    response=client.get('/products')
    assert response.status_code==200
    assert b'demo rating' in response.data
