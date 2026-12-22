def test_add_update_remove_cart(signed_in,product):
    client=signed_in
    assert client.post(f'/cart/add/{product}',follow_redirects=True).status_code==200
    assert b'Test Headphones' in client.get('/cart').data
    assert client.post('/cart/update/1',data={'quantity':'3'},follow_redirects=True).status_code==200
    assert b'5,400' in client.get('/cart').data
    client.post('/cart/update/1',data={'quantity':'0'},follow_redirects=True)
    assert b'Room for something good' in client.get('/cart').data

def test_wishlist(signed_in,product):
    client=signed_in
    client.post(f'/wishlist/toggle/{product}')
    assert b'Test Headphones' in client.get('/wishlist').data
    client.post(f'/wishlist/toggle/{product}')
    assert b'future favourites' in client.get('/wishlist').data
