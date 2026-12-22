from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from models import db, Product, CartItem, Wishlist
cart=Blueprint('cart',__name__)
@cart.get('/cart')
@login_required
def view_cart():
    rows=CartItem.query.filter_by(user_id=current_user.id).all(); return render_template('cart.html', rows=rows, total=sum(r.product.sale_price*r.quantity for r in rows))
@cart.post('/cart/add/<int:product_id>')
@login_required
def add(product_id):
    item=Product.query.filter_by(id=product_id,active=True).first_or_404(); row=CartItem.query.filter_by(user_id=current_user.id,product_id=item.id).first()
    try: quantity=max(1,int(request.form.get('quantity','1')))
    except ValueError: quantity=1
    if item.stock < 1: flash('That product is out of stock.','error')
    elif (row.quantity if row else 0)+quantity>item.stock: flash(f'Only {item.stock} available. Please adjust the quantity.','error')
    else:
        if row: row.quantity+=quantity
        else: db.session.add(CartItem(user_id=current_user.id,product_id=item.id,quantity=quantity))
        db.session.commit(); flash(f'{item.name} added to your cart.','success')
    return redirect(request.referrer or url_for('cart.view_cart'))
@cart.post('/cart/update/<int:item_id>')
@login_required
def update(item_id):
    row=CartItem.query.filter_by(id=item_id,user_id=current_user.id).first_or_404()
    try: quantity=int(request.form.get('quantity','1'))
    except ValueError: quantity=0
    if quantity<=0: db.session.delete(row); flash('Item removed from your cart.','success')
    elif quantity>row.product.stock: flash(f'Only {row.product.stock} in stock.','error')
    else: row.quantity=quantity; flash('Cart updated.','success')
    db.session.commit(); return redirect(url_for('cart.view_cart'))
@cart.post('/wishlist/toggle/<int:product_id>')
@login_required
def toggle_wishlist(product_id):
    Product.query.filter_by(id=product_id,active=True).first_or_404(); row=Wishlist.query.filter_by(user_id=current_user.id,product_id=product_id).first()
    if row: db.session.delete(row); flash('Removed from your wishlist.','success')
    else: db.session.add(Wishlist(user_id=current_user.id,product_id=product_id)); flash('Saved to your wishlist.','success')
    db.session.commit(); return redirect(request.referrer or url_for('cart.wishlist'))
@cart.get('/wishlist')
@login_required
def wishlist(): return render_template('wishlist.html', rows=Wishlist.query.filter_by(user_id=current_user.id).all())
