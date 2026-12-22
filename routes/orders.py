import re, secrets
from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from models import db, Order, OrderItem, CartItem
orders=Blueprint('orders',__name__)
@orders.route('/checkout',methods=['GET','POST'])
@login_required
def checkout():
    rows=CartItem.query.filter_by(user_id=current_user.id).all()
    if not rows: flash('Your cart is empty.','info'); return redirect(url_for('products.catalog'))
    if request.method=='POST':
        name=request.form.get('customer_name','').strip(); phone=request.form.get('phone','').strip(); address=request.form.get('address','').strip(); city=request.form.get('city','').strip(); state=request.form.get('state','').strip(); pin=request.form.get('pin_code','').strip()
        if not all([name,address,city,state]) or len(name)>100 or len(address)>250 or not re.fullmatch(r'[0-9+() -]{7,20}',phone) or not re.fullmatch(r'[0-9A-Za-z -]{4,10}',pin): flash('Please check the delivery details and try again.','error')
        elif any(r.quantity>r.product.stock for r in rows): flash('Some cart quantities exceed available stock. Please update your cart.','error'); return redirect(url_for('cart.view_cart'))
        else:
            subtotal=sum(r.product.sale_price*r.quantity for r in rows); total=subtotal+(0 if subtotal>=2999 else 99); method=request.form.get('payment_method','cod')
            if method!='cod': flash('Online payment is not enabled until a verified payment gateway is configured.','error'); return render_template('checkout.html',rows=rows,subtotal=subtotal,total=total)
            order=Order(order_number='SE-'+secrets.token_hex(4).upper(),user_id=current_user.id,customer_name=name,phone=phone,address=address,city=city,state=state,pin_code=pin,total=total,payment_method='cod')
            db.session.add(order); db.session.flush()
            for row in rows:
                db.session.add(OrderItem(order_id=order.id,product_id=row.product_id,product_name=row.product.name,unit_price=row.product.sale_price,quantity=row.quantity)); row.product.stock-=row.quantity; db.session.delete(row)
            db.session.commit(); flash(f'Order {order.order_number} has been placed.','success'); return redirect(url_for('orders.history'))
    subtotal=sum(r.product.sale_price*r.quantity for r in rows)
    return render_template('checkout.html',rows=rows,subtotal=subtotal,total=subtotal+(0 if subtotal>=2999 else 99))
@orders.get('/orders')
@login_required
def history(): return render_template('orders.html', orders=Order.query.filter_by(user_id=current_user.id).order_by(Order.created_at.desc()).all())
