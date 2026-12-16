import os
import uuid
from functools import wraps

from flask import (
    Flask, render_template, request, redirect, url_for,
    flash, session, abort
)
from flask_login import (
    LoginManager, login_user, logout_user,
    login_required, current_user
)
from werkzeug.security import generate_password_hash, check_password_hash
from slugify import slugify

from models import db, Admin, Image, Blog

app = Flask(__name__)
app.config['SECRET_KEY'] = 'change-this-to-a-long-random-string-in-production'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///cms.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['UPLOAD_FOLDER'] = os.path.join('static', 'uploads', 'images')
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16 MB

ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'webp'}

db.init_app(app)

login_manager = LoginManager()
login_manager.login_view = 'admin_login'
login_manager.login_message = 'Please log in to access this page.'
login_manager.init_app(app)

@login_manager.user_loader
def load_user(user_id):
    return Admin.query.get(int(user_id))

def init_database():
    """Create tables and a default admin if none exists."""
    with app.app_context():
        db.create_all()
        if not Admin.query.filter_by(username='admin').first():
            admin = Admin(
                username='admin',
                password_hash=generate_password_hash('admin123')
            )
            db.session.add(admin)
            db.session.commit()
            print('>>> Default admin created: admin / admin123')
            print('>>> CHANGE THIS PASSWORD IMMEDIATELY in production!')

@app.route('/')
def home():
    gallery_images = Image.query.order_by(Image.uploaded_at.desc()).limit(6).all()
    recent_blogs = Blog.query.filter_by(published=True).order_by(
        Blog.created_at.desc()
    ).limit(3).all()
    return render_template(
        'index.html',
        gallery_images=gallery_images,
        recent_blogs=recent_blogs
    )


@app.route('/blog/')
def blog_list():
    blogs = Blog.query.filter_by(published=True).order_by(
        Blog.created_at.desc()
    ).all()
    return render_template('blog_list.html', blogs=blogs)


@app.route('/blog/<slug>')
def blog_detail(slug):
    blog = Blog.query.filter_by(slug=slug, published=True).first_or_404()
    return render_template('blog_detail.html', blog=blog)

@app.route('/admin/login/', methods=['GET', 'POST'])
def admin_login():
    if current_user.is_authenticated:
        return redirect(url_for('admin_dashboard'))

    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')

        admin = Admin.query.filter_by(username=username).first()
        if admin and check_password_hash(admin.password_hash, password):
            login_user(admin)
            flash('Welcome back!', 'success')
            return redirect(url_for('admin_dashboard'))

        flash('Invalid username or password', 'error')

    return render_template('admin/login.html')


@app.route('/admin/logout/')
@login_required
def admin_logout():
    logout_user()
    flash('You have been logged out.', 'success')
    return redirect(url_for('admin_login'))

@app.route('/admin/')
@app.route('/admin/dashboard/')
@login_required
def admin_dashboard():
    stats = {
        'images': Image.query.count(),
        'blogs': Blog.query.count(),
        'published': Blog.query.filter_by(published=True).count(),
    }
    recent_blogs = Blog.query.order_by(Blog.created_at.desc()).limit(5).all()
    recent_images = Image.query.order_by(Image.uploaded_at.desc()).limit(6).all()
    return render_template(
        'admin/dashboard.html',
        stats=stats,
        recent_blogs=recent_blogs,
        recent_images=recent_images
    )

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


@app.route('/admin/images/')
@login_required
def admin_images():
    images = Image.query.order_by(Image.uploaded_at.desc()).all()
    return render_template('admin/images.html', images=images)


@app.route('/admin/images/upload/', methods=['GET', 'POST'])
@login_required
def upload_image():
    if request.method == 'POST':
        file = request.files.get('image_file')
        title = request.form.get('title', '').strip()

        if not file or file.filename == '':
            flash('Please choose an image file.', 'error')
            return redirect(request.url)

        if not allowed_file(file.filename):
            flash('Only PNG, JPG, JPEG, GIF, WEBP are allowed.', 'error')
            return redirect(request.url)

        ext = file.filename.rsplit('.', 1)[1].lower()
        unique_name = f'{uuid.uuid4().hex}.{ext}'

        os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
        saved_path = os.path.join(app.config['UPLOAD_FOLDER'], unique_name)
        file.save(saved_path)

        image = Image(
            title=title,
            filename=unique_name,
            filepath=f'/static/uploads/images/{unique_name}'
        )
        db.session.add(image)
        db.session.commit()

        flash('Image uploaded successfully.', 'success')
        return redirect(url_for('admin_images'))

    return render_template('admin/upload_image.html')


@app.route('/admin/images/<int:image_id>/delete', methods=['POST'])
@login_required
def delete_image(image_id):
    image = Image.query.get_or_404(image_id)

    # Remove file from disk too
    full_path = os.path.join(app.config['UPLOAD_FOLDER'], image.filename)
    if os.path.exists(full_path):
        os.remove(full_path)

    db.session.delete(image)
    db.session.commit()
    flash('Image deleted.', 'success')
    return redirect(url_for('admin_images'))

@app.route('/admin/blogs/')
@login_required
def admin_blogs():
    blogs = Blog.query.order_by(Blog.created_at.desc()).all()
    return render_template('admin/blogs.html', blogs=blogs)


def _unique_slug(title, current_id=None):
    """Generate a unique slug from a title."""
    base = slugify(title) or 'post'
    slug = base
    counter = 1
    while True:
        query = Blog.query.filter_by(slug=slug)
        if current_id:
            query = query.filter(Blog.id != current_id)
        if not query.first():
            return slug
        counter += 1
        slug = f'{base}-{counter}'


@app.route('/admin/blogs/new/', methods=['GET', 'POST'])
@login_required
def new_blog():
    if request.method == 'POST':
        title = request.form.get('title', '').strip()
        content = request.form.get('content', '').strip()
        published = request.form.get('published') == 'on'
        cover_image = request.form.get('cover_image', '').strip()

        if not title or not content:
            flash('Title and content are required.', 'error')
            return redirect(request.url)

        blog = Blog(
            title=title,
            slug=_unique_slug(title),
            content=content,
            cover_image=cover_image,
            published=published
        )
        db.session.add(blog)
        db.session.commit()
        flash('Blog post created.', 'success')
        return redirect(url_for('admin_blogs'))

    images = Image.query.order_by(Image.uploaded_at.desc()).all()
    return render_template('admin/blog_form.html', blog=None, images=images)


@app.route('/admin/blogs/<int:blog_id>/edit', methods=['GET', 'POST'])
@login_required
def edit_blog(blog_id):
    blog = Blog.query.get_or_404(blog_id)

    if request.method == 'POST':
        title = request.form.get('title', '').strip()
        content = request.form.get('content', '').strip()
        published = request.form.get('published') == 'on'
        cover_image = request.form.get('cover_image', '').strip()

        if not title or not content:
            flash('Title and content are required.', 'error')
            return redirect(request.url)

        blog.title = title
        blog.content = content
        blog.published = published
        blog.cover_image = cover_image
        blog.slug = _unique_slug(title, current_id=blog.id)
        db.session.commit()
        flash('Blog post updated.', 'success')
        return redirect(url_for('admin_blogs'))

    images = Image.query.order_by(Image.uploaded_at.desc()).all()
    return render_template('admin/blog_form.html', blog=blog, images=images)


@app.route('/admin/blogs/<int:blog_id>/delete', methods=['POST'])
@login_required
def delete_blog(blog_id):
    blog = Blog.query.get_or_404(blog_id)
    db.session.delete(blog)
    db.session.commit()
    flash('Blog post deleted.', 'success')
    return redirect(url_for('admin_blogs'))

@app.route('/admin/settings/', methods=['GET', 'POST'])
@login_required
def admin_settings():
    if request.method == 'POST':
        action = request.form.get('action')

        # --- Change username ---
        if action == 'username':
            new_username = request.form.get('new_username', '').strip()
            current_password = request.form.get('current_password', '')

            if not check_password_hash(current_user.password_hash, current_password):
                flash('Current password is incorrect.', 'error')
            elif not new_username:
                flash('Username cannot be empty.', 'error')
            elif len(new_username) < 3:
                flash('Username must be at least 3 characters.', 'error')
            elif Admin.query.filter(Admin.username == new_username, Admin.id != current_user.id).first():
                flash('That username is already taken.', 'error')
            else:
                current_user.username = new_username
                db.session.commit()
                flash(f'Username changed to "{new_username}".', 'success')
            return redirect(url_for('admin_settings'))

        # --- Change password ---
        if action == 'password':
            current_password = request.form.get('current_password', '')
            new_password = request.form.get('new_password', '')
            confirm_password = request.form.get('confirm_password', '')

            if not check_password_hash(current_user.password_hash, current_password):
                flash('Current password is incorrect.', 'error')
            elif len(new_password) < 6:
                flash('New password must be at least 6 characters.', 'error')
            elif new_password != confirm_password:
                flash('New passwords do not match.', 'error')
            else:
                current_user.password_hash = generate_password_hash(new_password)
                db.session.commit()
                flash('Password changed successfully.', 'success')
            return redirect(url_for('admin_settings'))

    return render_template('admin/settings.html')

if __name__ == '__main__':
    init_database()
    app.run(debug=True, host='127.0.0.1', port=5000)