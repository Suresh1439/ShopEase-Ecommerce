import re
from pathlib import Path
from uuid import uuid4
from flask import Blueprint, render_template, request, redirect, url_for, flash, current_app
from models import db, User, Product, Category, Order
from routes import admin_required
admin=Blueprint('admin',__name__,url_prefix='/admin')
@admin.get('/')
@admin_required
def dashboard():
    return render_template('admin_dashboard.html',products=Product.query.filter_by(active=True).count(),customers=User.query.filter_by(role='customer').count(),orders=Order.query.count(),revenue=db.session.query(db.func.coalesce(db.func.sum(Order.total),0)).filter_by(status='Delivered').scalar(),recent_orders=Order.query.order_by(Order.created_at.desc()).limit(6).all(),inventory=Product.query.filter_by(active=True).order_by(Product.stock.asc()).limit(8).all())
@admin.route('/products',methods=['GET','POST'])
@admin_required
def manage_products():
    if request.method=='POST':
        name=request.form.get('name','').strip(); category=Category.query.get(request.form.get('category_id',type=int)); price=request.form.get('price',type=int); stock=request.form.get('stock',type=int); discount=request.form.get('discount',0,type=int); desc=request.form.get('description','').strip(); slug=re.sub(r'[^a-z0-9]+','-',name.lower()).strip('-')+'-'+uuid4().hex[:5]
        if not name or len(name)>140 or not category or price is None or price<1 or stock is None or stock<0 or discount is None or not 0<=discount<=90 or not desc: flash('Please provide valid product details.','error')
        else:
            upload=request.files.get('image'); image_url=request.form.get('image_url','').strip()
            if upload and upload.filename:
                suffix=Path(upload.filename).suffix.lower(); header=upload.stream.read(16); upload.stream.seek(0)
                valid=(suffix=='.png' and header.startswith(b'\x89PNG\r\n\x1a\n')) or (suffix in {'.jpg','.jpeg'} and header.startswith(b'\xff\xd8\xff')) or (suffix=='.webp' and header.startswith(b'RIFF') and header[8:12]==b'WEBP')
                if not valid: flash('Use a valid PNG, JPG, or WebP product image.','error'); return redirect(url_for('admin.manage_products'))
                filename=uuid4().hex+suffix; upload.save(Path(current_app.config['UPLOAD_FOLDER'])/filename); image_url='/static/uploads/'+filename
            item=Product(name=name,slug=slug,category=category,price=price,stock=stock,discount=discount,description=desc,image_url=image_url,image_alt=name,featured=request.form.get('featured')=='yes')
            db.session.add(item); db.session.commit(); flash('Product created.','success'); return redirect(url_for('admin.manage_products'))
    return render_template('admin_products.html', items=Product.query.order_by(Product.created_at.desc()).all(), categories=Category.query.order_by(Category.name).all())
@admin.post('/products/<int:product_id>/delete')
@admin_required
def delete_product(product_id):
    item=Product.query.get_or_404(product_id); item.active=False; db.session.commit(); flash('Product hidden from the catalog.','success'); return redirect(url_for('admin.manage_products'))
@admin.post('/products/<int:product_id>/edit')
@admin_required
def edit_product(product_id):
    item=Product.query.get_or_404(product_id); price=request.form.get('price',type=int); stock=request.form.get('stock',type=int); discount=request.form.get('discount',type=int)
    if price is None or price<1 or stock is None or stock<0 or discount is None or not 0<=discount<=90: flash('Please enter valid price, stock and discount.','error')
    else: item.price=price; item.stock=stock; item.discount=discount; db.session.commit(); flash('Product updated.','success')
    return redirect(url_for('admin.manage_products'))
@admin.get('/orders')
@admin_required
def manage_orders(): return render_template('admin_orders.html',orders=Order.query.order_by(Order.created_at.desc()).all())
@admin.get('/customers')
@admin_required
def customers(): return render_template('admin_customers.html',customers=User.query.filter_by(role='customer').order_by(User.created_at.desc()).all())
@admin.post('/orders/<int:order_id>/status')
@admin_required
def update_status(order_id):
    order=Order.query.get_or_404(order_id); status=request.form.get('status')
    if status not in {'Placed','Processing','Shipped','Delivered','Cancelled'}: flash('Invalid order status.','error')
    else: order.status=status; db.session.commit(); flash('Order status updated.','success')
    return redirect(url_for('admin.manage_orders'))
