from app import app
from application.model import *


with app.app_context():
    db.create_all()
    
    define_admin = Role(id = 'admin', name = 'admin')    
    define_manager = Role(id = 'manager', name = 'manager')
    define_user = Role(id = 'normal_user', name = 'normal_user')

    db.session.add(define_admin)
    db.session.add(define_manager)
    db.session.add(define_user)
   

    try:
        db.session.commit()
    except:
        pass