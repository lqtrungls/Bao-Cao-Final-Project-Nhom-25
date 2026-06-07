import os
import re
import time
from functools import wraps
from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify
from werkzeug.utils import secure_filename
from config import Config
from models import db, User, Product, Cart


def _allowed_image(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in Config.ALLOWED_IMAGE_EXTENSIONS


def _ensure_default_data():
    if User.query.filter_by(username='admin').first() is None:
        admin_user = User(username='admin', password='admin', email='admin@example.com')
        db.session.add(admin_user)
        db.session.commit()

    if Product.query.count() == 0:
        samples = [
            Product(name='RX-78-2 Gundam (HG 1/144)', price=350000, category='Gundam', image='RX-78-2.jpg', description='Mô hình Gundam cổ điển.', old_price=None, type='HG', is_featured=True, is_sale=False),
            Product(name='Strike Freedom Gundam (MGEX)', price=1950000, category='Gundam', image='Strike Freedom Gundam.png', description='Phiên bản cao cấp.', old_price=None, type='MG', is_featured=True, is_sale=False),
            Product(name='Gundam Barbatos Lupus (HG)', price=480000, category='Gundam', image='Gundam Barbatos Lupus.webp', description='Từ Iron-Blooded Orphans.', old_price=520000, type='HG', is_featured=True, is_sale=True),
            Product(name='Unicorn Gundam (RG)', price=1050000, category='Gundam', image='Unicorn Gundam.jpg', description='Chuyển đổi Psycho-Frame.', old_price=1200000, type='RG', is_featured=True, is_sale=True),
            Product(name='Wing Gundam Zero EW (MG)', price=1100000, category='Gundam', image='Wing Gundam Zero EW.jpg', description='Endless Waltz.', old_price=1300000, type='MG', is_featured=True, is_sale=True),
            Product(name='Zaku II Green (HG)', price=320000, category='Zaku', image='Zaku II Green.jpg', description='Mô hình Zaku cổ điển.', old_price=None, type='HG', is_featured=True, is_sale=False),
            Product(name='Gundam Exia (MG)', price=850000, category='Gundam', image='Gundam Exia.jpg', description='Mô hình MG chi tiết cao.', old_price=None, type='MG', is_featured=False, is_sale=False),
            Product(name='Sazabi Ver.Ka (MG)', price=2200000, category='Gundam', image='Sazabi Ver.Ka.jpg', description='Phiên bản Ver.Ka cao cấp.', old_price=None, type='MG', is_featured=False, is_sale=False),
            Product(name='SD Gundam Unicorn', price=250000, category='Gundam', image='SD Unicorn.jpg', description='Mô hình SD dễ thương.', old_price=None, type='SD', is_featured=False, is_sale=False),
            Product(name='PG Unleashed RX-78-2', price=6500000, category='Gundam', image='PG Unleashed.jpg', description='Phiên bản Perfect Grade cao cấp nhất.', old_price=None, type='PG', is_featured=False, is_sale=False),
        ]
        db.session.bulk_save_objects(samples)
        db.session.commit()



app = Flask(__name__, static_folder='static', template_folder='templates')
app.config.from_object(Config)
db.init_app(app)

with app.app_context():
    if not os.path.exists(app.config['UPLOAD_FOLDER']):
        os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
    db.create_all()
    _ensure_default_data()


def create_app():
    return app

def get_current_user():
    username = session.get('username')
    if username:
        return User.query.filter_by(username=username).first()
    return None


def login_required(view):
    @wraps(view)
    def wrapped_view(*args, **kwargs):
        if get_current_user() is None:
            return redirect(url_for('login'))
        return view(*args, **kwargs)
    return wrapped_view


def admin_required(view):
    @wraps(view)
    def wrapped_view(*args, **kwargs):
        user = get_current_user()
        if user is None or user.username != 'admin':
            flash('Bạn không có quyền truy cập trang này.', 'error')
            return redirect(url_for('login'))
        return view(*args, **kwargs)
    return wrapped_view


@app.context_processor
def inject_context():
    user = get_current_user()
    cart_count = 0
    if user:
        cart_count = db.session.query(db.func.sum(Cart.quantity)).filter_by(user_id=user.id).scalar() or 0
    return {'current_user': user, 'cart_count': cart_count}


@app.route('/')
def index():
    featured = Product.query.filter_by(is_featured=True).order_by(Product.created_at.desc()).limit(4).all()
    sale = Product.query.filter(Product.is_sale == True, Product.old_price.isnot(None)).order_by((Product.old_price - Product.price).desc()).limit(4).all()
    categories = ['HG', 'MG', 'RG', 'SD', 'PG']
    return render_template('index.html', featured=featured, sale=sale, categories=categories)


@app.route('/products')
def products():
    selected_type = request.args.get('type', '')
    page = request.args.get('page', 1, type=int)
    query = Product.query
    page_title = 'Tất cả sản phẩm'

    if selected_type:
        if selected_type.upper() == 'SALE':
            query = query.filter(Product.is_sale == True, Product.old_price.isnot(None)).order_by((Product.old_price - Product.price).desc())
            page_title = 'Sản phẩm đang giảm giá'
        else:
            query = query.filter_by(type=selected_type).order_by(Product.id.desc())
            page_title = f'Sản phẩm {selected_type}'
    else:
        query = query.order_by(Product.id.desc())

    pagination = query.paginate(page=page, per_page=12, error_out=False)
    types = ['HG', 'MG', 'RG', 'SD', 'PG']
    return render_template('products.html', products=pagination.items, pagination=pagination, selected_type=selected_type, page_title=page_title, types=types)


@app.route('/products/<int:product_id>')
def product_detail(product_id):
    product = Product.query.get_or_404(product_id)
    discount = None
    if product.old_price:
        try:
            discount = round(100 - (product.price / product.old_price * 100))
        except Exception:
            discount = None
    return render_template('product_detail.html', product=product, discount=discount)


@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')
        user = User.query.filter_by(username=username, password=password).first()
        if user:
            session['username'] = user.username
            flash('Đăng nhập thành công!', 'success')
            return redirect(url_for('index'))
        flash('Sai tên đăng nhập hoặc mật khẩu!', 'error')
    return render_template('login.html')


@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')
        email = request.form.get('email', '').strip()

        if len(password) <= 6:
            flash('Mật khẩu phải có hơn 6 ký tự!', 'error')
        elif not re.match(r'^[^@\s]+@[^@\s]+\.[^@\s]+$', email):
            flash('Email không hợp lệ!', 'error')
        elif User.query.filter_by(username=username).first():
            flash('Tên đăng nhập đã tồn tại! Vui lòng chọn tên khác.', 'error')
        else:
            db.session.add(User(username=username, password=password, email=email))
            db.session.commit()
            flash('Đăng ký thành công! Vui lòng đăng nhập.', 'success')
            return redirect(url_for('login'))
    return render_template('register.html')


@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))


@app.route('/forgot-password', methods=['GET', 'POST'])
def forgot_password():
    message = ''
    message_type = ''
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        email = request.form.get('email', '').strip()
        user = User.query.filter_by(username=username, email=email).first()
        if user:
            message = f'Mật khẩu của bạn là: <strong>{user.password}</strong><br>Vui lòng ghi nhớ và đổi mật khẩu sau khi đăng nhập.'
            message_type = 'success'
        else:
            message = 'Tên đăng nhập hoặc email không đúng!'
            message_type = 'error'
    return render_template('forgot_password.html', message=message, message_type=message_type)


@app.route('/change-password', methods=['GET', 'POST'])
@login_required
def change_password():
    user = get_current_user()
    if request.method == 'POST':
        current_password = request.form.get('current_password', '')
        new_password = request.form.get('new_password', '')
        confirm_password = request.form.get('confirm_password', '')

        if current_password != user.password:
            flash('Mật khẩu hiện tại không đúng!', 'error')
        elif new_password != confirm_password:
            flash('Mật khẩu mới và xác nhận không khớp!', 'error')
        elif len(new_password) < 6:
            flash('Mật khẩu mới phải có ít nhất 6 ký tự!', 'error')
        else:
            user.password = new_password
            db.session.commit()
            flash('Đổi mật khẩu thành công!', 'success')
            return redirect(url_for('index'))

    return render_template('change_password.html')


@app.route('/cart', methods=['GET', 'POST'])
@login_required
def cart():
    user = get_current_user()
    if request.method == 'POST':
        action = request.form.get('action')
        cart_id = request.form.get('cart_id', type=int)
        quantity = request.form.get('quantity', type=int, default=1)
        item = Cart.query.filter_by(id=cart_id, user_id=user.id).first()

        if action == 'update' and item:
            if quantity > 0:
                item.quantity = quantity
            else:
                db.session.delete(item)
            db.session.commit()
        elif action == 'remove' and item:
            db.session.delete(item)
            db.session.commit()
        elif action == 'clear':
            Cart.query.filter_by(user_id=user.id).delete()
            db.session.commit()

        return redirect(url_for('cart'))

    items = Cart.query.filter_by(user_id=user.id).all()
    total = sum(item.quantity * item.product.price for item in items)
    total_items = sum(item.quantity for item in items)
    return render_template('cart.html', items=items, total=total, total_items=total_items)


@app.route('/cart/add/<int:product_id>')
@login_required
def add_to_cart(product_id):
    user = get_current_user()
    product = Product.query.get_or_404(product_id)
    item = Cart.query.filter_by(user_id=user.id, product_id=product.id).first()
    if item:
        item.quantity += 1
    else:
        item = Cart(user_id=user.id, product_id=product.id, quantity=1)
        db.session.add(item)
    db.session.commit()
    flash('Đã thêm sản phẩm vào giỏ hàng!', 'success')
    return redirect(url_for('cart'))


@app.route('/api/add_to_cart', methods=['POST'])
def api_add_to_cart():
    user = get_current_user()
    if not user:
        return jsonify(success=False, message='Vui lòng đăng nhập để thêm vào giỏ hàng', redirect=url_for('login'))

    product_id = request.json.get('id') if request.is_json else request.form.get('id', type=int)
    quantity = request.json.get('quantity', 1) if request.is_json else request.form.get('quantity', type=int, default=1)
    product = Product.query.get(product_id)

    if not product:
        return jsonify(success=False, message='Sản phẩm không tồn tại')

    item = Cart.query.filter_by(user_id=user.id, product_id=product.id).first()
    if item:
        item.quantity += quantity
    else:
        item = Cart(user_id=user.id, product_id=product.id, quantity=quantity)
        db.session.add(item)

    db.session.commit()
    return jsonify(success=True, message='Đã thêm sản phẩm vào giỏ hàng')


@app.route('/api/clear_cart', methods=['POST'])
def api_clear_cart():
    user = get_current_user()
    if not user:
        return jsonify(success=False, message='Chưa đăng nhập')

    Cart.query.filter_by(user_id=user.id).delete()
    db.session.commit()
    return jsonify(success=True, message='Giỏ hàng đã được xóa')


@app.route('/api/get_cart_count')
def api_get_cart_count():
    user = get_current_user()
    if not user:
        return jsonify(count=0)
    count = db.session.query(db.func.sum(Cart.quantity)).filter_by(user_id=user.id).scalar() or 0
    return jsonify(count=count)


@app.route('/admin/models')
@admin_required
def admin_models():
    products = Product.query.order_by(Product.id.asc()).all()
    return render_template('admin/models.html', products=products)


@app.route('/admin/models/add', methods=['GET', 'POST'])
@admin_required
def admin_add_model():
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        price = request.form.get('price', type=float)
        category = request.form.get('category', '').strip()
        description = request.form.get('description', '').strip()
        type_value = request.form.get('type', '').strip()
        is_featured = bool(request.form.get('is_featured'))
        is_sale = bool(request.form.get('is_sale'))
        old_price = request.form.get('old_price', type=float)

        image_filename = 'models_default_img.jpeg'
        image_file = request.files.get('image')
        if image_file and image_file.filename:
            if _allowed_image(image_file.filename):
                filename = secure_filename(image_file.filename)
                image_filename = f"{int(os.path.getmtime(image_file.stream.name)) if hasattr(image_file.stream, 'name') else ''}_{filename}"
                image_path = os.path.join(Config.UPLOAD_FOLDER, image_filename)
                image_file.save(image_path)
            else:
                flash('Chỉ chấp nhận file ảnh (JPEG, JPG, PNG, GIF, WEBP)!', 'error')
                return redirect(url_for('admin_add_model'))

        product = Product(
            name=name,
            price=price or 0,
            category=category,
            description=description,
            type=type_value,
            old_price=old_price,
            is_featured=is_featured,
            is_sale=is_sale,
            image=image_filename,
        )
        db.session.add(product)
        db.session.commit()
        flash('Thêm sản phẩm thành công!', 'success')
        return redirect(url_for('admin_models'))

    return render_template('admin/add_model.html')


@app.route('/admin/models/edit/<int:product_id>', methods=['GET', 'POST'])
@admin_required
def admin_edit_model(product_id):
    product = Product.query.get_or_404(product_id)
    if request.method == 'POST':
        product.name = request.form.get('name', product.name).strip()
        product.price = request.form.get('price', type=float) or product.price
        product.category = request.form.get('category', product.category).strip()
        product.description = request.form.get('description', product.description).strip()
        product.type = request.form.get('type', product.type).strip()
        product.is_featured = bool(request.form.get('is_featured'))
        product.is_sale = bool(request.form.get('is_sale'))
        product.old_price = request.form.get('old_price', type=float)

        image_file = request.files.get('image')
        if image_file and image_file.filename:
            if _allowed_image(image_file.filename):
                filename = secure_filename(image_file.filename)
                image_filename = f"{int(time.time())}_{filename}"
                image_path = os.path.join(Config.UPLOAD_FOLDER, image_filename)
                image_file.save(image_path)
                product.image = image_filename
            else:
                flash('Chỉ chấp nhận file ảnh (JPEG, JPG, PNG, GIF, WEBP)!', 'error')
                return redirect(url_for('admin_edit_model', product_id=product.id))

        db.session.commit()
        flash('Cập nhật sản phẩm thành công!', 'success')
        return redirect(url_for('admin_models'))

    return render_template('admin/edit_model.html', product=product)


@app.route('/admin/models/delete/<int:product_id>', methods=['POST'])
@admin_required
def admin_delete_model(product_id):
    product = Product.query.get_or_404(product_id)
    if product.image and product.image != 'models_default_img.jpeg':
        image_path = os.path.join(Config.UPLOAD_FOLDER, product.image)
        if os.path.exists(image_path):
            os.remove(image_path)
    db.session.delete(product)
    db.session.commit()
    flash('Xóa sản phẩm thành công!', 'success')
    return redirect(url_for('admin_models'))


@app.route('/admin/users')
@admin_required
def admin_users():
    users = User.query.order_by(User.id.asc()).all()
    return render_template('admin/users.html', users=users)


@app.route('/admin/users/add', methods=['GET', 'POST'])
@admin_required
def admin_add_user():
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')
        email = request.form.get('email', '').strip()

        if User.query.filter_by(username=username).first():
            flash('Tên đăng nhập đã tồn tại!', 'error')
        else:
            db.session.add(User(username=username, password=password, email=email))
            db.session.commit()
            flash('Thêm user thành công!', 'success')
            return redirect(url_for('admin_users'))

    return render_template('admin/add_user.html')


@app.route('/admin/users/edit/<int:user_id>', methods=['GET', 'POST'])
@admin_required
def admin_edit_user(user_id):
    user = User.query.get_or_404(user_id)
    if request.method == 'POST':
        user.username = request.form.get('username', user.username).strip()
        user.password = request.form.get('password', user.password)
        user.email = request.form.get('email', user.email).strip()
        db.session.commit()
        flash('Cập nhật user thành công!', 'success')
        return redirect(url_for('admin_users'))
    return render_template('admin/edit_user.html', user=user)


@app.route('/admin/users/delete/<int:user_id>', methods=['POST'])
@admin_required
def admin_delete_user(user_id):
    user = User.query.get_or_404(user_id)
    if user.username == 'admin':
        flash('Không thể xóa tài khoản admin.', 'error')
        return redirect(url_for('admin_users'))
    db.session.delete(user)
    db.session.commit()
    flash('Xóa user thành công!', 'success')
    return redirect(url_for('admin_users'))


if __name__ == '__main__':
    app = create_app()
    app.run(debug=True)
