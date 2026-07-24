from flask_restful import Api, Resource, reqparse, fields, marshal_with, marshal

from application.model import *
from application.auth import *
from application.cache_instance import cache
import datetime as d


from role_required import *      

import matplotlib.pyplot as plt
import os
from sqlalchemy import desc  

from flask import request, jsonify, make_response
from flask_jwt_extended import get_jwt_identity, jwt_required

api = Api(prefix='/api')

parser = reqparse.RequestParser()



class Api_admin(Resource):

    @jwt_required()
    @role_required(['admin'])
    @cache.cached(timeout=50)
    def get(self):
        u = User.query.filter_by(role_id = "admin").first()
        print(u.username)
        return make_response(jsonify({"name" : u.username, "email" : u.email}), 200)

class Api_managers(Resource):

    @jwt_required()
    @role_required(['admin', 'manager'])
    def get(self):
        managers = {}
        m1 = User.query.filter_by(role_id = 'manager').all()
        
        if len(m1) == 0:
            return make_response(jsonify({"message" : "No manager found"}), 404 )
        else:
            for m in m1:
                managers[m.id] =  {"id": m.id,"email": m.email,"name" : m.username, "active": m.active}
            return make_response(managers, 200)


class Api_pending_managers(Resource):

    @jwt_required()
    @role_required(['admin', 'manager'])
    def get(self):

        managers = {}
        m1 = User.query.filter_by(role_id = 'manager', active = False).all()
        
        if len(m1) == 0:
            return make_response(jsonify({"message" : "No approval request for manager registration"}), 404 )
        else:
            for m in m1:
                managers[m.id] =  {"id": m.id,"email": m.email,"name" : m.username,}
            return make_response(managers, 200)

class Api_users(Resource):
    def get(self):

        all_users = {}
        u1 = User.query.filter_by(role_id = 'normal_user').all()
        for user in u1:
            all_users[user.id] = user.username
        return all_users


class Api_all_categories_for_admin(Resource):

    @jwt_required()
    @role_required(['admin', 'manager'])
    #@cache.cached(timeout=50)
    def get(self): 
        try:
            current_user = get_jwt_identity()
            
            categories = {}
            c1 = Category.query.filter(Category.is_approved == True, Category.c_soft_delete == False).order_by(desc(Category.c_created_at)).all()
           
            for cat in c1:
                revenue = 0.0
                for p in cat.products:
                        revenue += p.revenue
    

                categories[cat.c_id] = {"category_id": cat.c_id,"category_name" : cat.c_name, "category_image_url": cat.c_image_url,"category_visibility" : cat.c_visibility, "category_description" : cat.c_description, "category_tags" : cat.c_tags,"category_is_approved" : cat.is_approved, "current_no._of_product" : cat.c_product_count, "current_revenue_generated": revenue}
            
            return make_response(categories, 200)
        except Exception as e:
            
            print(f'Error: {str(e)}')  # Log the exception message for debugging
            return make_response(jsonify({'message' : "Internmmmal Server Error"}), 400)
        
class Api_particular_category_detail(Resource):

    
    def get(self, c_id):
        print("ddd")
        try:
   
            print("xx",c_id)
            c = Category.query.get(c_id)
            
            print("mewwww")
            if not c:
                return make_response(jsonify({'message' : "No such product exists"}), 404)

            if c and c.c_soft_delete:
                return make_response(jsonify({'message' : "No such product exists"}), 404)
            
                
            return make_response(jsonify({"category_id": c.c_id, "category_name": c.c_name,"category_description" : c.c_description, "category_image_url" : c.c_image_url,"category_visibility" : c.c_visibility, "category_tags" : c.c_tags}), 200)

        except Exception as e:
            print(f'Error: {str(e)}')  # Log the exception message for debugging
            return make_response(jsonify({'message' : "Internal Server Error"}), 400)

class Api_categories(Resource):

    @jwt_required()
    #@role_required(['admin', 'manager'])
    def get(self): 
        
        try:
            
            current_user = get_jwt_identity()
            
            if current_user['role_id'] == 'admin':
                categories = Category.query.filter(Category.is_approved == False,Category.denied_approval == False, Category.c_soft_delete == False).order_by(desc(Category.c_created_at)).all()

                
                pending_categories = {}
                for cat in categories:
                    pending_categories[cat.c_id] = {"category_id": cat.c_id, "category_name": cat.c_name,"category_visibility" : cat.c_visibility,"category_description": cat.c_description,"category_image_url": cat.c_image_url,"category_tags" : cat.c_tags,"category_product_count" : cat.c_product_count, "category_manager_id" : cat.c_manager_id}
                return make_response(jsonify(pending_categories), 200)
            elif current_user['role_id'] == 'manager':
                
                categories = Category.query.filter(Category.c_manager_id == current_user['id'], Category.c_soft_delete == False).order_by(desc(Category.c_created_at)).all()
                
                print(categories)
                if len(categories)>0:
                    categories_by_this_manager = {}

                    for cat in categories:
                        revenue = 0.0
                        if len( cat.products) > 0:
                            for p in cat.products:
                                revenue += p.revenue

                        categories_by_this_manager[cat.c_id] = {"category_id" : cat.c_id,"category_name" : cat.c_name, "category_description" : cat.c_description, "category_image_url": cat.c_image_url, "category_tags" : cat.c_tags, "current_no_of_product" : len( cat.products),"category_is_approved" : cat.is_approved,"category_visibility" : cat.c_visibility,"denied_approval" : cat.denied_approval, "current_revenue_generated": revenue}
                

                    return make_response(categories_by_this_manager, 200)
                else:
                    return make_response(jsonify({"message": "No Categories created by you"}), 404)
            else:
                categories = {}
                
                c1 = Category.query.filter(Category.c_visibility == True,  Category.is_approved == True,   Category.c_product_count > 0, Category.c_soft_delete == False).order_by(desc(Category.c_created_at)).all()
                for cat in c1:
                    print("koookokookookookookookookookookookookook")
                    # Calculate current revenue generated for the category
                    revenue = 0.0

                    for p in cat.products:
                        revenue += p.revenue
        

                    categories[cat.c_id] = {"category_id" : cat.c_id, "category_name" : cat.c_name, "category_image_url": cat.c_image_url, "category_description" : cat.c_description,"category_visibility" : cat.c_visibility, "category_tags" : cat.c_tags, "current_no_of_product" : cat.c_product_count, "current_revenue_generated": revenue}
                
                return make_response(categories, 200)

        except Exception as e:
            print(f'Error: {str(e)}')  # Log the exception message for debugging
            return make_response(jsonify({'message' : "Internal Server Error"}), 400)


    @jwt_required()
    @role_required(['admin', 'manager'])
    def post(self, id):
        
        try:

            print("meoww")
            current_user = get_jwt_identity()
            print(current_user)

            if current_user["id"] != id:
                print("geee")
                return make_response(jsonify({"message" : "unauthorized access"}), 401)
                
            u = User.query.get(id)
            role = u.role_id

            
            category_name = request.form.get('category_name')
            category_description = request.form.get('category_description')
            category_tags = request.form.get('category_tags')
            
            
            c = Category.query.filter(Category.c_name == category_name, Category.c_manager_id == id, Category.c_soft_delete == False).all()
            
            if not c:
                if 'category_image' in request.files:
                    
                    category_image = request.files['category_image']
                    print("kkkkkkjjjjjjjjjj", category_image)
                    _, f_ext = os.path.splitext(category_image.filename)
                    image_name = f'category_{id}_{category_name}{f_ext}'  # Generate a unique name for the image
                    image_path = os.path.join('static', 'category_images', image_name)  # Define the path to save the image
                    category_image.save(image_path)  # Save the image to the defined path
                    category_image_url = f'static/category_images/{image_name}'  # Save the image path to the model
                else:
                    category_image_url = f'static/category_images/default_category.png'
                    

                print(category_image_url)
                print("Before creating a new_c instance")
                new_c = Category(
                    c_name = category_name,
                    c_description = category_description, 
                    c_image_url = category_image_url,
                    
                    c_tags = category_tags,
                    c_manager_id = id, #info["category_manager_id"]
                    )
                print("After creating a new_c instance", new_c) 
                
                db.session.add(new_c)
                db.session.commit()
                
                response = {
                    "category_name"  : new_c.c_name,
                    "category_description" : new_c.c_description,
                    "category_image_url" : new_c.c_image_url,
                    "category_tags" : new_c.c_tags,
                    "category_manager_id" : new_c.c_manager_id
                }  
                
                return make_response(jsonify(response), 201)
            else:
                print("jaaaa", c)
                return make_response(jsonify({"message" : "Category already exists"}), 400)
        except Exception as e:
            print("bhawww")
            print(f'Error: {str(e)}')  # Log the exception message for debugging
            return make_response(jsonify({'message' : "Inerstternal Server Error"}), 500)


    @jwt_required()
    @role_required(['admin', 'manager'])
    def put(self, id, c_id):

        try:


            current_user = get_jwt_identity()
            print(current_user, "aaaaaaaaaaaaaaaaaaaaaaa")

            if current_user["id"] != id:
                print("geee")
                return make_response(jsonify({"message" : "unauthorized access"}), 401)
            
            c = Category.query.get(c_id) 
            u = User.query.get(id)
            if c.c_manager_id == id or u.role_id == 'admin':

  
                # Access the form data directly
                category_name = request.form.get('category_name')
                category_description = request.form.get('category_description')
                category_tags = request.form.get('category_tags')
                print("ddSDSD",category_description, category_name, category_tags)

                if 'category_image' in request.files:
                    print("kkllklkllklk")
                    category_image = request.files['category_image']
                    print("kkkkkkjjjjjjjjjj", category_image)
                    _, f_ext = os.path.splitext(category_image.filename)
                    image_name = f'category_{id}_{category_name}{f_ext}'  # Generate a unique name for the image
                    image_path = os.path.join('static', 'category_images', image_name)  # Define the path to save the image
                    category_image.save(image_path)  # Save the image to the defined path
                    category_image_url = f'static/category_images/{image_name}'  # Save the image path to the model
                else:
                    category_image_url = c.c_image_url
                
                
                c.c_name = category_name
                c.c_description = category_description
                c.c_image_url = category_image_url
                c.c_tags = category_tags
                c.is_approved = False

                db.session.commit()
                #return make_response(jsonify({"category_name" : c.c_name, "category_description" : c.c_description, "category_image_url" : c.c_image_url, "category_tags" : c.c_tags, "category_product_count": c.c_product_count }), 200) 
                return make_response(jsonify({"status":"Sent for admin approval"}), 204)

            else:
                print("dusre manager ka banaya manager tu update nhi kr skta bey kyuki tu manager nhi hai")
                return make_response(jsonify({"message" : "unauthorized aceess, this category is not created by you"}), 200)


        except Exception as e:
            print(f'Error: {str(e)}')  # Log the exception message for debugging
            return make_response(jsonify({'message' : "Internal Server Error"}), 400)


    @jwt_required()
    @role_required(['admin', 'manager'])
    def delete(self,id, c_id):
        try:
            current_user = get_jwt_identity()
            print(current_user)
            
            if current_user["id"] != id:
                
                return make_response(jsonify({"message" : "unauthorized access"}), 401)

                
            c = Category.query.get(c_id)
            u = User.query.get(id)
            if c.c_manager_id == id or u.role_id == 'admin':

                if c.c_products and any(p.p_purchases for p in c.c_products):
                    c.c_soft_delete = True
                    c.c_visibility = False

                    db.session.commit()

                    for p in c.c_products:
                        p.p_soft_delete = True
                        db.session.commit()
                    return make_response(jsonify({"status": "Soft deleted the category"}), 204)
                elif c.c_products:
                    image_path = None
                    if c.c_image_url != 'static/category_images/default_category.png':
                        image_name = c.c_image_url.split('/')[-1]
                        image_path = os.path.join('static', 'category_images', image_name)
                    if image_path and os.path.exists(image_path):
                        os.remove(image_path)
                    
                    db.session.delete(c)
                    db.session.commit()
                    return make_response(jsonify({"message" : "Deleted"}), 204)
                else:
                    if c:
                        db.session.delete(c)
                        db.session.commit()
                        return make_response(jsonify({"message" : "Deleted"}), 204)
                    else:
                        return make_response(jsonify({"message": "No such category found"}), 404)
            
            else:
                print("dusre manager ka banaya category tu delete nhi kr skta bey kyu ki tu na toh admin hai aur na hi asli manager")
                return {"message" : "unauthorized aceess, this category can notbe deleted by you"}

        except Exception as e:
            print(f'Error: {str(e)}')  # Log the exception message for debugging
            return make_response(jsonify({'message' : "Internal Server Error"}), 400)

##############################################################################################################################################################################################################3
    

class Api_allproducts(Resource):

    def get(self):
        all_products = {}
        p1 = Product.query.filter_by(p_soft_delete = False).order_by(desc(Product.p_created_at)).all()
        
        for p in p1:
            out_of_stock = False
            if p.p_count == 0:
                out_of_stock = True
            c_id = p.category_id
            c = Category.query.get(c_id)
            c_name = c.c_name
            

            all_products[p.p_id] = {"product_id": p.p_id,"product_name": p.p_name,"product_image_url" : p.p_image_url, "manufacture_date" : p.manufacture_date, "expiry_date" : p.expiry_date, "rate" : p.rate, "unit" : p.unit, "product_count" : p.p_count,"out_of_stock" : out_of_stock, "category_name" : c_name, "category_id" : p.category_id, "revenue_generated" : p.revenue}
        return make_response(jsonify(all_products), 200)


class Api_allproducts_of_cat(Resource):

    @jwt_required()
    @role_required(['admin', 'manager', 'normal_user'])
    def get(self, id, c_name):

        try:

            
            current_user = get_jwt_identity()      

            if current_user["id"] != id:
                print("geee")
                return {"message" : "unauthorized access"}, 401      
            all_products = {}
            p1 = Product.query.all()
            
            
            c1 = Category.query.filter_by(c_name=c_name, c_soft_delete = False).first()
            if not c1:
                return make_response(jsonify({'message' : "No such category at this store"}), 404)
            print(c1.c_id,"hellooo")
            
            c_products = c1.products
            
            if c_products :
                products_of_this_Category_at_this_store = {}

                for p in c_products:
                    
                    if ( p.p_soft_delete == False ):
                        
                        quantity_selected = 1
                        out_of_stock = False
                        if p.p_count == 0:
                            out_of_stock = True

                        products_of_this_Category_at_this_store[p.p_id] = {"product_id": p.p_id, "product_name": p.p_name,"product_image_url" : p.p_image_url, "manufacture_date" : p.manufacture_date, "expiry_date" : p.expiry_date, "rate" : p.rate, "unit" : p.unit, "product_count" : p.p_count, "out_of_stock" : out_of_stock,"quantity_selected" : quantity_selected, "category_name" : c_name,"category_id" : p.category_id, "revenue_generated" : p.revenue}
                return make_response(jsonify(products_of_this_Category_at_this_store), 200)
            else:
                return make_response(jsonify({'message' : "No products of this category is created till now "}), 400)
        except Exception as e:
            print("doddododo")
            print(f'Error: {str(e)}')  # Log the exception message for debugging
            return make_response(jsonify({'message' : "Internal Server Error"}), 400)



class Api_particular_product_detail(Resource):

    
    def get(self, p_id):
        print("ddd")
        try:
   
            print("xxxx",p_id)
            p = Product.query.filter(Product.p_id == p_id, Product.p_soft_delete == False).first()
            
            print("mewwww")
            if not p:
                return make_response(jsonify({'message' : "No such product exists"}), 404)
            out_of_stock = False
            if p.p_count == 0:
                out_of_stock = True
            
            product_detail={}
            product_detail[p.p_id] = {"product_id": p.p_id, "product_name": p.p_name,"product_image_url" : p.p_image_url, "manufacture_date" : p.manufacture_date, "expiry_date" : p.expiry_date, "rate" : p.rate, "unit" : p.unit, "product_count" : p.p_count, "out_of_stock" : out_of_stock, "category_id" : p.category_id}
            return make_response(jsonify(product_detail), 200)

        except Exception as e:
            print(f'Error: {str(e)}')  # Log the exception message for debugging
            return make_response(jsonify({'message' : "Internal Server Error"}), 400)

class Api_all_products_by_man(Resource):

    @jwt_required()
    @role_required(['admin', 'manager'])
    def get(self, id):

        try:
            print("yha tak aaya")
            current_user = get_jwt_identity()      

            if current_user["id"] != id:
                return {"message" : "unauthorized access"}, 401      
            all_products = {}
            p1 = Product.query.filter_by(p_soft_delete = False).order_by(desc(Product.p_created_at)).all()
            print(p1,"vv")
            m = Product.query.filter_by(p_soft_delete = False).all()
            print(m)

            if p1:
                for p in p1:
                    c = Category.query.get(p.category_id)
                    c_name = c.c_name
                    m_id = c.c_manager_id
                    if id == m_id:
                        if ( p.p_soft_delete == False ):
                            out_of_stock = False
                            if p.p_count == 0:
                                out_of_stock = True
                            all_products[p.p_id] = {"product_id": p.p_id, "product_name": p.p_name,"product_image_url" : p.p_image_url, "manufacture_date" : p.manufacture_date, "expiry_date" : p.expiry_date, "rate" : p.rate, "unit" : p.unit, "product_count" : p.p_count, "out_of_stock" : out_of_stock, "category_name" : c_name,"category_id" : p.category_id, "revenue_generated" : p.revenue}
    
                print(jsonify(all_products))
                return make_response(jsonify(all_products), 200)

            else:
                return make_response(jsonify({'message' : "No products created till now "}), 400)
        except Exception as e:
            print(f'Error: {str(e)}')  # Log the exception message for debugging
            return make_response(jsonify({'message' : "Internal Server Error"}), 400)




class Api_products_of_cat_by_man(Resource):

    @jwt_required()
    @role_required(['admin', 'manager'])
    def get(self, id, c_name):

        try:

            
            current_user = get_jwt_identity()      

            if current_user["id"] != id:
                print("geee")
                return {"message" : "unauthorized access"}, 401      
            all_products = {}

            p1 = Product.query.filter_by(p_soft_delete = False).order_by(desc(Product.p_created_at)).all()
            
            print(c_name, id)
            c1 = Category.query.filter_by(c_name=c_name, c_manager_id=id, c_soft_delete = False).first()
            print(c1)
            if not c1:
                return make_response(jsonify({'message' : "No such category at this store"}), 404)
            
            c_products = c1.products
            if c_products :
                products_of_this_Category_at_this_store = {}

                for p in c_products:
                    if ( p.p_soft_delete == False ):
                        out_of_stock = False
                        if p.p_count == 0:
                            out_of_stock = True
                        products_of_this_Category_at_this_store[p.p_id] = {"product_id": p.p_id, "product_name": p.p_name,"product_image_url" : p.p_image_url, "manufacture_date" : p.manufacture_date, "expiry_date" : p.expiry_date, "rate" : p.rate, "unit" : p.unit, "product_count" : p.p_count, "out_of_stock" : out_of_stock, "category_name" : c_name,"category_id" : p.category_id, "revenue_generated" : p.revenue}
                return make_response(jsonify(products_of_this_Category_at_this_store), 200)
            else:
                return make_response(jsonify({'message' : "No products of this category is created till now "}), 400)
        except Exception as e:
            print(f'Error: {str(e)}')  # Log the exception message for debugging
            return make_response(jsonify({'message' : "Internal Server Error"}), 400)



    @jwt_required()
    @role_required(['admin', 'manager'])
    def post(self, id, c_name):

        try:
            
            current_user = get_jwt_identity()
            print(current_user)
            

            if current_user["id"] != id:
                print("geee")
                return {"message" : "unauthorized access"}, 401


            c = Category.query.filter_by(c_name=c_name, c_manager_id=id, c_soft_delete = False).first()
            if not c:
                return make_response(jsonify({"message": "Category not found"}), 404)
            c_id = c.c_id
            c_p = c.products

            if c.is_approved == False:
                return make_response(jsonify({"message" : "Category has not been approved by admin. so you cannot add products"}), 400)

            product_name = request.form.get('product_name')
            manufacture_date = request.form.get('manufacture_date')
            expiry_date = request.form.get('expiry_date')
            rate = request.form.get('rate')
            unit = request.form.get('unit')
            product_count = request.form.get('product_count')
            print(manufacture_date,product_count, product_name, expiry_date, rate, unit, product_count, "mmmmmmmm")


            if 'product_image' in request.files:
                print("lllll")
                product_image = request.files['product_image']

                _, f_ext = os.path.splitext(product_image.filename)
                image_name = f'product_{id}_{c_name}_{product_name}{f_ext}'
                image_path = os.path.join('static', 'product_images', image_name)
                product_image.save(image_path)
                product_image_url = f'static/product_images/{image_name}'
            else:
                product_image_url = f'static/product_images/default_product.png'
            print(product_image_url)


            
            manufacture_date = datetime.strptime(manufacture_date, '%Y-%m-%d')
            expiry_date = datetime.strptime(expiry_date, '%Y-%m-%d')
            
            #print(manufacture_date)

            if int(rate) <= 0 or int(product_count) <= 0 or expiry_date <= manufacture_date:
                return make_response(jsonify({"message":"please Enter Valid Credentials"}), 400)
            
            else:
                p = Product.query.filter_by(p_name = product_name, category_id = c_id, p_soft_delete = False).first()
                
                if p:
                    return make_response(jsonify({"message":"This product is already available at this shop"}), 400)
                else:


                    p1 = Product(p_name = product_name, p_image_url = product_image_url, manufacture_date = manufacture_date, expiry_date = expiry_date, rate = rate, unit = unit, p_count = product_count, category_id = c_id)
                    
                    db.session.add(p1)
                    c_p.append(p1)
                    db.session.commit()
                    c.c_product_count += 1
                    db.session.commit()
                    return make_response(jsonify({"product_name": product_name, "product_image_url" : product_image_url, "manufacture_date" : manufacture_date, "expiry_date" : expiry_date, "rate" : rate, "unit" : unit, "product_count" : product_count, "category_id" : c_id}), 202)
        except Exception as e:
            print(f'Error: {str(e)}')  # Log the exception message for debugging
            return make_response(jsonify({'message' : "Internal Server Error"}), 400)

    @jwt_required()
    @role_required(['admin', 'manager'])
    def put(self,id,c_id,p_id):

        try:
            current_user = get_jwt_identity()
            print(current_user)

            if current_user["id"] != id:
                print("geee")
                return {"message" : "unauthorized access"}, 401

                
            p = Product.query.get(p_id)
            c = Category.query.get(c_id)


            product_name = request.form.get('product_name')
            manufacture_date = request.form.get('manufacture_date')
            expiry_date = request.form.get('expiry_date')
            rate = request.form.get('rate')
            unit = request.form.get('unit')
            product_count = request.form.get('product_count')
            print(manufacture_date,product_count, product_name, expiry_date, rate, unit, product_count, "mmmmmmmm")


            if 'product_image' in request.files:
                
                product_image = request.files['product_image']

                _, f_ext = os.path.splitext(product_image.filename)
                image_name = f'product_{id}_{c_id}_{product_name}{f_ext}'
                image_path = os.path.join('static', 'product_images', image_name)
                product_image.save(image_path)
                product_image_url = f'static/product_images/{image_name}'
            else:
                
                product_image_url = p.p_image_url

            manufacture_date = datetime.strptime(manufacture_date, '%Y-%m-%d')
            expiry_date = datetime.strptime(expiry_date, '%Y-%m-%d')


            print(manufacture_date, expiry_date)


            p.p_name = product_name
            p.p_image_url = product_image_url
            p.manufacture_date = manufacture_date
            p.expiry_date = expiry_date
            p.rate = rate
            p.unit = unit
            p.p_count = product_count

            db.session.commit()
            
            return make_response(jsonify({"product_name": product_name, "product_image_url" : product_image_url, "manufacture_date" : manufacture_date, "expiry_date" : expiry_date, "rate" : rate, "unit" : unit, "product_count" : product_count, "category_id" : c_id}), 202)

        except Exception as e:
            print(f'Error: {str(e)}')  # Log the exception message for debugging
            return make_response(jsonify({'message' : "Internal Server Error"}), 400)
    
    @jwt_required()
    @role_required(['admin', 'manager'])
    def delete(self, id, c_id, p_id):

        try:
            current_user = get_jwt_identity()
            print(current_user)

            if current_user["id"] != id:
                
                return {"message" : "unauthorized access"}, 401

            p = Product.query.get(p_id)
            c = Category.query.get(c_id)
   
            if p and not p.p_purchases:
                
                db.session.delete(p)
                db.session.commit()
            
                image_url = p.p_image_url

                if image_url:
                    image_path = os.path.join('static', image_url)
                    if os.path.exists(image_path):
                        print("moye_moye_mil gya image")
                        os.remove(image_path)
                    else:
                        print("path nhi mila yarrr")

                
                c.c_product_count -= 1
                db.session.commit()
                
                return {"message": "Deleted"}, 202  
            elif p and p.p_purchases:
                c.c_product_count -= 1
                p.p_soft_delete = True
                
                db.session.commit()
                return {"message" : "soft deleted the product"}, 202
            else:
                return {"message" : "product not found"}, 404
        
        except Exception as e:
            print(f'Error: {str(e)}')  # Log the exception message for debugging
            return {'message' : "Internal Server Error"}, 400 




#__________________________________________________API ROUTE WALA ___________________________________________________________________________________________________________________________


api.add_resource(Api_admin, "/admin_info")


api.add_resource(Api_managers, "/all_managers")
api.add_resource(Api_all_categories_for_admin, "/all_categories")

api.add_resource(Api_pending_managers, "/all_pending_managers")
api.add_resource(Api_users, "/all_users")

api.add_resource(Api_particular_category_detail, "/category_details/<int:c_id>")
api.add_resource(Api_categories, "/categories_by_role", "/update_categories/<int:id>/<int:c_id>","/add_category/<int:id>","/delete_category/<int:id>/<int:c_id>")


api.add_resource(Api_allproducts, "/all_products_details")
api.add_resource(Api_allproducts_of_cat, "/all_products_of_cat/<int:id>/<string:c_name>")
api.add_resource(Api_particular_product_detail, "/product_details/<int:p_id>")


api.add_resource(Api_all_products_by_man, "/all_products_by_man/<int:id>")
api.add_resource(Api_products_of_cat_by_man, "/products_by_cat_details/<int:id>/<string:c_name>", "/add_product/<int:id>/<string:c_name>","/update_product/<int:id>/<int:c_id>/<int:p_id>","/delete_product/<int:id>/<int:c_id>/<int:p_id>")
api.add_resource(User_registrationAPI, '/register')
api.add_resource(User_loginAPI, '/login')
#_____________________________________________________________________________________________________________________________________________________________________________________________
