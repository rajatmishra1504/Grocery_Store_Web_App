from flask_restful import Api, Resource, reqparse
from flask_jwt_extended import create_access_token
from werkzeug.security import generate_password_hash, check_password_hash
from flask import request, jsonify, make_response
from datetime import timedelta

from application.model import *
#from application.resources import *

class User_registrationAPI(Resource):

    def post(self):

        data = request.get_json()

        if data.get('username') and data.get('email') and data.get('password') and data.get('role'):

            new_user = User(username=data['username'], email = data['email'], password = generate_password_hash(data['password']),active = True, role_id = data['role'] )

            

            if data['role'] == 'admin':
                if User.query.filter_by(role_id = 'admin').all() :
                    print(User, "fgggregger")
                    return make_response(jsonify({"message" : "Admin already exist. We cannot have more than one admin"}), 409)
                
                db.session.add(new_user)
                db.session.commit()

                return make_response(jsonify({"message" : "Successfully registerd as admin...enjoy"}), 201)

            elif data['role'] == 'manager':

                if User.query.filter_by(email=data['email'] , username=data['username'] , role_id = 'manager').first() :
                    return make_response(jsonify({'message' : 'Manager with this email address/username already exists bro. Try with different username or email address'}), 409)
                new_manager = User(username=data['username'], email = data['email'], password = generate_password_hash(data['password']), active = False, role_id = data['role'] )
                
                db.session.add(new_manager)
                db.session.commit()

                return make_response(jsonify({"message" : "New manager is successfully registerd...enjoy"}), 201)
            
            else:
                print("ASDFDVDSDDDDDDDD")
                if User.query.filter_by(email=data['email'] , username=data['username'] , role_id = 'normal_user').first() :
                    return make_response(jsonify({"message" : "User with this email address/username already exists bro. Try with different username or email address"}), 409)
                                

                db.session.add(new_user)
                db.session.commit()

                return make_response(jsonify({"message" : "New User is successfully registerd...enjoy"}), 201)

        else:
            return make_response(jsonify({"message" : "Missing details"}), 400)

class User_loginAPI(Resource):
    def post(self):
        data = request.get_json()

        if data.get('username') and data.get('email') and  data.get('password') and data.get('role'):

            user =  User.query.filter_by(email = data['email'], role_id = data['role']).first()
            
            if user : 
                id = user.id
                if data['role'] == 'manager':
                    if not user.active:
                        return make_response(jsonify({"message" : "Can't login as manager has not been approved yet"}), 404)

                if check_password_hash(user.password, data["password"]) :


                    identity = {'id' : user.id, 'email' : user.email, 'role_id' : user.role_id}

                    

                    #generating access token for jwt
                    access_token = create_access_token(identity = identity, expires_delta= timedelta(days=2))

                    return make_response(jsonify({"access_token" : access_token, "id" : user.id, "email" : user.email, "role" : user.role_id}), 200)
                return make_response(jsonify({"message" : "Wrong Password or username"}), 401)
            return make_response(jsonify({"message" : "user doesnot exist with this email id"}), 404)
        else:
            return make_response(jsonify({"message" : "Missing details"}), 400)



