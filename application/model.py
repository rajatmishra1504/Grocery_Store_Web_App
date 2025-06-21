from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import ForeignKey
from sqlalchemy import text, exc as sa_exc
from datetime import datetime, timedelta
import warnings
warnings.simplefilter('ignore', category=sa_exc.SAWarning)
db = SQLAlchemy()

class User(db.Model):

    id = db.Column(db.Integer, primary_key = True)
    username = db.Column(db.String(255), nullable = False)
    email = db.Column(db.String(255), nullable = False)
    password = db.Column(db.String(128))

    active = db.Column(db.Boolean(), default=True)
    approved = db.Column(db.Boolean, default=False)


    # Many-to-Many relationship for normal users and categories
    categories = db.relationship('Category', secondary='user_category', backref = db.backref('user_categories', overlaps="categories,users"))

    # One-to-Many relationship for admin and manager users
    managed_categories = db.relationship('Category', backref='manager', lazy='dynamic', cascade='all, delete-orphan')


    role_id = db.Column(db.String(255), db.ForeignKey('role.id'))
    role = db.relationship('Role', backref=db.backref('user', lazy='dynamic'))

    cart_items = db.relationship('CartItem', backref='user', lazy=True)    

    def __repr__(self):
        return f"<User {self.username}>"
   
#________________________________________________________________

class Role(db.Model):
    id = db.Column(db.String, primary_key = True)
    name = db.Column(db.String(250), unique=True)

#_____________________________________________________________
class Category(db.Model):
    c_id = db.Column(db.Integer(), primary_key = True)
    c_name = db.Column(db.String(50), nullable = False)
    c_description = db.Column(db.Text)
    c_image_url = db.Column(db.String(200))  # Store the URL to the image or icon
    c_visibility = db.Column(db.Boolean, default=True)
    c_tags = db.Column(db.String(100))  # Store tags as a comma-separated string
    c_product_count = db.Column(db.Integer, default=0)
    
    c_created_at = db.Column(db.DateTime, default=datetime.utcnow)

    is_approved = db.Column(db.Boolean(), default=False)
    denied_approval = db.Column(db.Boolean(), default=False)
    reg_denial_reason = db.Column(db.Text)



    delete_request = db.Column(db.Boolean(), default=False)
    delete_denial_reason = db.Column(db.Text)
    
    c_soft_delete = db.Column(db.Boolean(), default=False)

    c_products = db.relationship('Product', backref='category', cascade='all, delete-orphan')

    c_purchases = db.relationship('Purchase', cascade='all, delete-orphan', backref='pur_category')

    # Many-to-Many relationship for normal users and categories
    users = db.relationship('User', secondary='user_category', backref='category_users', lazy='dynamic', overlaps="categories,users")

    # Many-to-One relationship with admin and manager
    c_manager_id = db.Column(db.Integer, db.ForeignKey('user.id'))

    def __repr__(self): 
        return f"<Category {self.c_name}>"

class CategoryUpdateRequest(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    category_id = db.Column(db.Integer, db.ForeignKey('category.c_id'), nullable=False)
    updated_name = db.Column(db.String(50))
    updated_description = db.Column(db.Text)
    updated_image_url = db.Column(db.String(200))
    updated_tags = db.Column(db.String(100))
    

    is_approved = db.Column(db.Boolean(), default=False)
    denied_approval = db.Column(db.Boolean(), default=False)
    denial_reason = db.Column(db.Text)




class Product(db.Model):
    p_id = db.Column(db.Integer, primary_key=True)
    p_name = db.Column(db.String(100), nullable=False)
    p_image_url = db.Column(db.String(200))
    manufacture_date = db.Column(db.DateTime)  # Assume UTC timestamps for manufacturing date
    expiry_date = db.Column(db.DateTime)
    rate = db.Column(db.Float)  # You can use Decimal if precision is required
    unit = db.Column(db.String(20))  # e.g., Rs/Kg, Rs/Litre, etc.
    p_count = db.Column(db.Float, default=0)
    revenue = db.Column(db.Float, default=0)
    category_id = db.Column(db.Integer, db.ForeignKey('category.c_id'))  # Associate product with a category
    p_category = db.relationship('Category', backref='products')

    p_created_at = db.Column(db.DateTime, default=datetime.utcnow)

    p_purchases = db.relationship('Purchase', cascade='all, delete-orphan', backref='pur_product')


    p_soft_delete = db.Column(db.Boolean(), default=False)

    cart___items = db.relationship('CartItem', backref='related_product', lazy=True,  cascade='all, delete-orphan')
    def __repr__(self):
        return f"<Product {self.p_name}>"


class CartItem(db.Model):
    __tablename__ = 'cart_item'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'))
    product_id = db.Column(db.Integer, db.ForeignKey('product.p_id'))
    quantity = db.Column(db.Float, default=1)
    
    owner = db.relationship('User', backref='relatedcartitems')
    product = db.relationship('Product', backref='related_cart_items')







class Purchase(db.Model):
    pur_id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    product_id = db.Column(db.Integer, ForeignKey('product.p_id', ondelete="CASCADE"))
    category_id = db.Column(db.Integer, db.ForeignKey('category.c_id', ondelete="CASCADE"))
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)
    quantity = db.Column(db.Float, nullable=False)
    total_amount = db.Column(db.Float, nullable=False)
    
    user = db.relationship('User', backref='purchases')
    product = db.relationship('Product', backref='purchase') #, cascade='all, delete-orphan', single_parent=True)
    category = db.relationship('Category', backref='purchase') #, cascade='all, delete-orphan', single_parent=True)



class role_user(db.Model):
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), primary_key = True)
    role_id = db.Column(db.String, db.ForeignKey('role.id'), primary_key = True)


class UserCategory(db.Model):
    __tablename__ = 'user_category'
    
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), primary_key=True)
    category_id = db.Column(db.Integer, db.ForeignKey('category.c_id'), primary_key=True)
 