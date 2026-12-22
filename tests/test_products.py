def test_search_and_category_filter(client,product):
    assert b'Test Headphones' in client.get('/products?q=headphones').data
    assert b'Test Headphones' in client.get('/products?category=1').data
    assert b'Test Headphones' not in client.get('/products?q=missing').data

def test_product_detail(client):
    response=client.get('/products/test-headphones')
    assert response.status_code==200
    assert b'Comfortable test headphones' in response.data
