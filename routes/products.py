from flask import Blueprint, render_template, request, abort
from models import Product, Category
products=Blueprint('products',__name__)
@products.get('/products')
def catalog():
    q=request.args.get('q','').strip(); category=request.args.get('category',''); sort=request.args.get('sort','featured')
    query=Product.query.filter_by(active=True)
    if q: query=query.filter(Product.name.ilike(f'%{q}%') | Product.description.ilike(f'%{q}%'))
    if category.isdigit(): query=query.filter_by(category_id=int(category))
    query=query.order_by(Product.price.asc() if sort=='price-low' else Product.price.desc() if sort=='price-high' else Product.created_at.desc())
    return render_template('products.html', items=query.all(), categories=Category.query.order_by(Category.name).all(), q=q, selected=category, sort=sort)
@products.get('/products/<slug>')
def detail(slug):
    item=Product.query.filter_by(slug=slug,active=True).first_or_404()
    related=Product.query.filter(Product.active.is_(True),Product.category_id==item.category_id,Product.id!=item.id).limit(4).all()
    return render_template('product_details.html',item=item,related=related)
