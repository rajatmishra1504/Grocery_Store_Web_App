from functools import wraps
from flask_jwt_extended import get_jwt_identity
from application.model import *

def role_required(roles):

    def decoator(fn):
        @wraps(fn)
        def wrapper(*args, **kwargs):
            try:
                curr_user = get_jwt_identity()
                id = curr_user.get('id')

                user = User.query.filter_by(id = id).first()
                if not user :
                    return {'message' : 'User not found'}, 404
                if not user.role_id in roles:
                    return {'message' : 'Unauthorised'}, 401
                return fn(*args, **kwargs)

            except Exception as e:
                return {'message': 'Internal Server Error'}, 500
        return wrapper
    return decoator
