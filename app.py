import os
from flask import Flask, render_template, request, redirect, url_for, flash, abort
from flask_login import LoginManager, current_user
from flask_wtf.csrf import CSRFProtect
from config import Config
from models import db, User, Category, Product
from routes.auth import auth
from routes.products import products
from routes.cart import cart
from routes.orders import orders
from routes.admin import admin

def create_app(test_config=None):
    app = Flask(__name__)
    app.config.from_object(Config)
    if test_config:
        app.config.update(test_config)
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
    db.init_app(app)
    CSRFProtect(app)
    login = LoginManager(app)
    login.login_view = 'auth.login'
    login.login_message_category = 'info'
    @login.user_loader
    def load_user(user_id): return db.session.get(User, int(user_id))
    app.register_blueprint(auth)
    app.register_blueprint(products)
    app.register_blueprint(cart)
    app.register_blueprint(orders)
    app.register_blueprint(admin)
    @app.context_processor
    def shared_context():
        return {'cart_count': sum(x.quantity for x in current_user.cart_items) if current_user.is_authenticated else 0}
    @app.get('/')
    def index():
        catalog=Product.query.filter_by(active=True)
        featured=catalog.order_by(Product.featured.desc(),Product.created_at.desc()).limit(8).all()
        trending=catalog.filter_by(featured=True).order_by(Product.created_at.desc()).limit(4).all()
        arrivals=catalog.order_by(Product.created_at.desc()).limit(4).all()
        offers=catalog.filter(Product.discount>0).order_by(Product.discount.desc()).limit(4).all()
        bestsellers=catalog.order_by(Product.stock.asc()).limit(4).all()
        return render_template('index.html',featured=featured,trending=trending,arrivals=arrivals,offers=offers,bestsellers=bestsellers,categories=Category.query.order_by(Category.name).all())
    @app.get('/health')
    def health(): return {'status': 'ok'}
    @app.cli.command('init-db')
    def init_db():
        db.create_all()
        if Category.query.count() == 0:
            names = ['Audio', 'Phones', 'Computers', 'Wearables', 'Accessories']
            categories = {n: Category(name=n, slug=n.lower()) for n in names}
            db.session.add_all(categories.values()); db.session.flush()
            samples = [
                ('SonicPods Pro', 'Wireless earbuds with active noise cancellation and a clear, balanced sound.', 4499, 'Audio', '🎧', 18, 'https://images.unsplash.com/photo-1640901821270-6e9c47fbdc07?auto=format&fit=crop&w=800&q=80'),
                ('Pulse Bluetooth Speaker', 'Portable waterproof speaker with rich sound and all-day battery.', 3299, 'Audio', '🔊', 22, 'https://images.unsplash.com/photo-1608043152269-423dbba4e7e1?auto=format&fit=crop&w=800&q=80'),
                ('Nova Smartwatch', 'Bright AMOLED display, health tracking and a lightweight steel frame.', 5999, 'Wearables', '⌚', 14, 'https://images.unsplash.com/photo-1523275335684-37898b6baf30?auto=format&fit=crop&w=800&q=80'),
                ('Orbit 5G Phone', 'A vivid OLED display, fast 5G performance and a versatile camera system.', 24999, 'Phones', '📱', 10, 'https://images.unsplash.com/photo-1511707171634-5f897ff02aa9?auto=format&fit=crop&w=800&q=80'),
                ('AeroBook 14', 'A slim everyday laptop with a crisp display and long-lasting battery.', 52999, 'Computers', '💻', 8, 'https://images.unsplash.com/photo-1496181133206-80ce9b88a853?auto=format&fit=crop&w=800&q=80'),
                ('KeyPro Mechanical Keyboard', 'Compact mechanical keyboard with satisfying tactile switches.', 3999, 'Accessories', '⌨️', 20, 'https://images.unsplash.com/photo-1587829741301-dc798b83add3?auto=format&fit=crop&w=800&q=80'),
                ('Swift Wireless Mouse', 'Comfortable wireless mouse with precise tracking and quiet clicks.', 1499, 'Accessories', '🖱️', 30, 'https://images.unsplash.com/photo-1527814050087-3793815479db?auto=format&fit=crop&w=800&q=80'),
                ('Studio Headphones', 'Over-ear headphones tuned for detailed listening and comfortable wear.', 7999, 'Audio', '🎵', 12, 'https://images.unsplash.com/photo-1505740420928-5e560c06d30e?auto=format&fit=crop&w=800&q=80'),
                ('ChargeMax Power Bank', 'High-capacity portable charging with USB-C fast charging.', 2199, 'Accessories', '🔋', 25, 'https://images.unsplash.com/photo-1609091839311-d5365f9ff1c5?auto=format&fit=crop&w=800&q=80'),
                ('Volt USB-C Charger', 'Compact 45W USB-C charger for phones, tablets and laptops.', 1799, 'Accessories', '⚡', 28, 'https://images.unsplash.com/photo-1583863788434-e58a36330cf0?auto=format&fit=crop&w=800&q=80'),
            ]
            for i, (name, desc, price, cat, icon, stock, image_url) in enumerate(samples):
                db.session.add(Product(name=name, slug=name.lower().replace(' ', '-'), description=desc, price=price, discount=8 if i in (0,3,4) else 0, image_url=image_url, image_alt=name, category=categories[cat], stock=stock, featured=i < 6))
            db.session.commit()
        # Seed the requested next collection independently from the starter catalog.
        # The product slug check keeps this safe to run on every deployment.
        seed_categories = {c.name: c for c in Category.query.all()}
        new_samples = [
            ('Wireless Bluetooth Headphones','Comfortable over-ear Bluetooth headphones with soft memory-foam cushions, clear calls and up to 30 hours of listening time.',2499,20,'Audio',28,'https://images.unsplash.com/photo-1505740420928-5e560c06d30e?auto=format&fit=crop&w=900&q=80',True),
            ('Smart Watch','Everyday smartwatch with a bright touch display, activity tracking, message alerts and a lightweight water-resistant case.',2999,17,'Wearables',24,'https://images.unsplash.com/photo-1523275335684-37898b6baf30?auto=format&fit=crop&w=900&q=80',True),
            ('Bluetooth Earbuds','Pocket-size true wireless earbuds with touch controls, a compact charging case and crisp sound for calls and music.',1999,25,'Audio',35,'https://images.unsplash.com/photo-1640901821270-6e9c47fbdc07?auto=format&fit=crop&w=900&q=80',True),
            ('Mechanical Gaming Keyboard','Compact mechanical gaming keyboard with tactile switches, durable keycaps and adjustable RGB backlighting.',3999,25,'Accessories',16,'https://images.unsplash.com/photo-1587829741301-dc798b83add3?auto=format&fit=crop&w=900&q=80',True),
            ('Wireless Gaming Mouse','Ergonomic wireless gaming mouse with adjustable sensitivity, low-latency connection and programmable side buttons.',999,0,'Accessories',32,'https://images.unsplash.com/photo-1527814050087-3793815479db?auto=format&fit=crop&w=900&q=80',True),
            ('Portable Bluetooth Speaker','Portable Bluetooth speaker with room-filling sound, splash-resistant construction and a rechargeable battery for outings.',1999,10,'Audio',21,'https://images.unsplash.com/photo-1608043152269-423dbba4e7e1?auto=format&fit=crop&w=900&q=80',True),
            ('20,000mAh Power Bank','High-capacity 20,000mAh power bank with dual USB output, USB-C input and built-in charging protection.',1999,25,'Accessories',27,'https://images.unsplash.com/photo-1609091839311-d5365f9ff1c5?auto=format&fit=crop&w=900&q=80',False),
            ('USB-C Fast Charger','Compact 30W USB-C fast charger with intelligent power delivery for compatible phones, tablets and accessories.',999,20,'Accessories',40,'https://images.unsplash.com/photo-1583863788434-e58a36330cf0?auto=format&fit=crop&w=900&q=80',False),
            ('Full HD Webcam','1080p USB webcam with a wide-angle lens, built-in microphone and an adjustable privacy cover for meetings.',2499,12,'Computers',19,'https://images.unsplash.com/photo-1587825140708-dfaf72ae4b04?auto=format&fit=crop&w=900&q=80',True),
            ('Laptop Cooling Pad','Quiet dual-fan laptop cooling pad with adjustable height, USB power and a stable non-slip surface.',1299,0,'Computers',23,'https://images.unsplash.com/photo-1527864550417-7fd91fc51a46?auto=format&fit=crop&w=900&q=80',False),
        ]
        for name, description, original_price, discount, category_name, stock, image_url, trending in new_samples:
            slug=name.lower().replace(' ','-')
            if Product.query.filter_by(slug=slug).first():
                continue
            category=seed_categories[category_name]
            db.session.add(Product(name=name,slug=slug,description=description,price=original_price,discount=discount,category=category,stock=stock,image_url=image_url,image_alt=name,featured=trending))
        db.session.commit()
        print('Database and sample catalog are ready.')
    @app.cli.command('create-admin')
    def create_admin():
        import getpass
        email=input('Admin email: ').strip().lower()
        name=input('Admin name: ').strip()
        if not email or not name or User.query.filter_by(email=email).first():
            raise SystemExit('Enter a valid new email and name.')
        password=getpass.getpass('Admin password (12+ characters): ')
        if len(password)<12: raise SystemExit('Use at least 12 characters.')
        user=User(name=name,email=email,role='admin'); user.set_password(password)
        db.session.add(user); db.session.commit(); print('Administrator account created.')
    @app.errorhandler(403)
    def forbidden(_): return render_template('error.html', code=403, message='You do not have permission to view this page.'), 403
    @app.errorhandler(404)
    def missing(_): return render_template('error.html', code=404, message='We could not find that page.'), 404
    return app

app = create_app()
if __name__ == '__main__': app.run(debug=app.config['DEBUG'])
