from models import db, Order, Product

def test_checkout_creates_order_and_decrements_stock(app,signed_in,product):
    client=signed_in
    client.post(f'/cart/add/{product}')
    response=client.post('/checkout',data={'customer_name':'Test Buyer','phone':'9876543210','address':'12 Sample Road','city':'Pune','state':'Maharashtra','pin_code':'411001','payment_method':'cod'},follow_redirects=True)
    assert b'has been placed' in response.data
    assert b'Test Headphones' in response.data
    with app.app_context():
        order=Order.query.one()
        assert order.total==1899
        assert order.status=='Placed'
        assert db.session.get(Product,product).stock==4

def test_checkout_rejects_online_payment(signed_in,product):
    client=signed_in; client.post(f'/cart/add/{product}')
    response=client.post('/checkout',data={'customer_name':'Test Buyer','phone':'9876543210','address':'12 Sample Road','city':'Pune','state':'Maharashtra','pin_code':'411001','payment_method':'online'})
    assert b'Online payment is not enabled' in response.data

def test_admin_routes_are_protected(app,admin_client):
    assert app.test_client().get('/admin/').status_code==302
    assert admin_client.get('/admin/').status_code==200

def test_admin_can_open_product_management(admin_client):
    assert admin_client.get('/admin/products').status_code==200
    assert admin_client.get('/admin/orders').status_code==200

def test_admin_product_create_edit_hide(app,admin_client):
    from models import Category
    with app.app_context(): category_id=Category.query.first().id
    response=admin_client.post('/admin/products',data={'name':'Admin Test Product','category_id':str(category_id),'price':'1500','stock':'7','discount':'10','description':'A product created during the admin test.'},follow_redirects=True)
    assert response.status_code==200
    with app.app_context():
        item=Product.query.filter_by(name='Admin Test Product').one()
        product_id=item.id
    response=admin_client.post(f'/admin/products/{product_id}/edit',data={'price':'1600','stock':'5','discount':'5'},follow_redirects=True)
    assert response.status_code==200
    with app.app_context():
        item=db.session.get(Product,product_id)
        assert item.price==1600 and item.stock==5 and item.discount==5
    response=admin_client.post(f'/admin/products/{product_id}/delete',follow_redirects=True)
    assert response.status_code==200
    with app.app_context(): assert db.session.get(Product,product_id).active is False
