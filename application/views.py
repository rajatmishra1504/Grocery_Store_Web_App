from flask import current_app as app, jsonify, make_response, send_file
from flask import Flask, render_template, request, redirect, flash, url_for
from flask import render_template_string
from .model import *
from flask_jwt_extended import get_jwt_identity, jwt_required
from role_required import *     
from .mail_service import send_message 
from sqlalchemy import desc  

import flask_excel as excel
from celery.result import AsyncResult
from .task import *
import os
# ___________INDEX_PAGE ______________________________________________
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/activate/manager/<int:manager_id>', methods=['GET'])
@jwt_required()
@role_required(['admin'])
def activate_manager(manager_id):

    try:

        manager = User.query.get(manager_id)

        if not manager or  manager.role_id != 'manager':

            response =  make_response(jsonify({"message" : "Manager not found"}), 404)
        else:

            manager.active = True
            db.session.commit()
            response = make_response(jsonify({"message" : "User Activated"}), 200)

        return response
    except Exception as e:
        app.logger.error(f"Error activating manager with ID {manager_id}: {str(e)}")
        response = make_response(jsonify({"message": "Internal Server Error"}), 500)
        return response

@app.route('/Approve_category/<int:id>/approve', methods = ['GET'])
def category(id):    
    
    category = Category.query.get(id)
    
    if not category:
        print("nnnnnnnnnnnn")
        return make_response(jsonify({"message": "Category Not found"}), 404)
    category.is_approved = True
    db.session.commit()
    
    return make_response(jsonify({"message": "Aproved"}), 200)



@app.route('/Denial_reg/<int:c_id>', methods = ['POST'])
def deny_category_approval(c_id):    
    try:
        c = Category.query.get(c_id)
        print("GGGGGGGGGRGRg")


        data = request.get_json()
        print("FATI0",data['msg'])
        if not c:
            print("nnnnnnnnnnnn")
            return make_response(jsonify({"message": "Category Not found"}), 404)
        c.denied_approval = True
        c.reg_denial_reason= str(data['msg'])
        db.session.commit()
        
        c_name = c.c_name
        c_description = c.c_description
        c_tags = c.c_tags

        manager_id = c.c_manager_id
        m = User.query.get(manager_id)
        manager_email = m.email
        manager_name = m.username

        # Sending email notification
        manager_email = manager_email  
        subject = f"Category Approval Request Denied for category {c_name}"
        content_body = render_template_string(
            """
            <html>
            <body style="background: linear-gradient(to right, rgba(234, 11, 11, 0.723), rgba(39, 172, 63, 0.5));">
                <div >
                    <p><h2>Dear {{ manager_name }},</h2></p><br>
                    <p><h3>The category delete request of category "{{ c_name }}" has been denied.</h3></p>
                </div>
                <table style="width: 100%; border-collapse: collapse;">
                    <tr style="background-image: linear-gradient(to right, rgba(8000, 1000, 8000, 0.9), rgba(4000,100 ,4, 0.5));">
                        <th style="border-bottom: 1px solid #ddd; padding: 8px; text-align: left;">Category Details</th>
                    </tr>
                    <tr style="background-image: linear-gradient(to right, rgba(8000, 1000, 8000, 0.9), rgba(4000,100 ,4, 0.5));">
                        <td style="border-bottom: 1px solid #ddd; padding: 8px; text-align: left;">
                            <strong>Name:</strong> {{ c_name }}<br>
                            <strong>Description:</strong> {{ c_description }}<br>
                            <strong>Tags:</strong> {{ c_tags }}<br>
                        </td>
                    </tr>
                </table>
                <p><h3><strong>Reason:</strong> {{ reason }}</h3></p>
                <br>
                <br>
                <p><h3><strong> Regards, Grocery Store Admin 👻</strong></h3></p>
            </body>
            </html>
            """,
            manager_name=manager_name,
            c_name=c_name,
            c_description = c_description,
            c_tags = c_tags,
            reason=data['msg'],

        )
        print("ggggggggggggggggggggggggggggggffffffffffffffffffffffffffffffffff")
        send_message(manager_email, subject, content_body)
        return make_response(jsonify({"message": "Aproved"}), 200)
    except Exception as e:
        return make_response(jsonify({"message": str(e)}), 500)


@app.route('/get_reg_denial_reason/<int:c_id>', methods = ['GET'])
def get_reg_denial_reason(c_id):    
    
    category = Category.query.get(c_id)
    
    if not category:
        
        return make_response(jsonify({"message": "Category Not found"}), 404)
    
    return make_response(jsonify({"denial_reason": category.reg_denial_reason}), 200)







@app.route('/temp_particular_cat_detail/<int:id>', methods = ['GET'])
def temp_particular_cat_details(id):
    try:
        cat = CategoryUpdateRequest.query.get(id)
        if not cat:
            return make_response(jsonify({'message' : "No such product exists"}), 404)
        return make_response(jsonify({"id": cat.id, "category_id": cat.category_id, "category_name": cat.updated_name,"category_img_url":cat.updated_image_url , "category_description" : cat.updated_description, "category_tags": cat.updated_tags}), 200)
    except Exception as e:
        print(f'Error: {str(e)}')
        return make_response(jsonify({'message' : "Internal Server Error"}), 400)


@app.route('/request_update_categories/<int:c_id>', methods = ['POST'])
def request_update_categories(c_id):
    try:
        temp_category_name = request.form.get('category_name')
        temp_category_description = request.form.get('category_description')
        temp_category_tags = request.form.get('category_tags')

        if 'category_image' in request.files:
            category_image = request.files['category_image']
            _, f_ext = os.path.splitext(category_image.filename)
            image_name = f'category_{c_id}_{temp_category_name}{f_ext}'  
            image_path = os.path.join('static', 'category_images', image_name)  
            category_image.save(image_path)  
            temp_category_image_url = f'static/category_images/{image_name}'  
        else:
            c = Category.query.get(c_id)

            temp_category_image_url = c.c_image_url

        temp_c = CategoryUpdateRequest(
            category_id = c_id,
            updated_name = temp_category_name,
            updated_description = temp_category_description,
            updated_image_url = temp_category_image_url,
            updated_tags = temp_category_tags,
        )
        db.session.add(temp_c)
        db.session.commit()

        return make_response(jsonify({"message":"Successfully sent your request to admin, please keep checking your mail for furthur update"}), 200) 
    except Exception as e:
        print(f'Error: {str(e)}')  
        return make_response(jsonify({'message' : "Internal Server Error"}), 500)


@app.route('/show_cat_update_req', methods=['GET'])
def show_cat_update_req():
    try:
        cat_updates = CategoryUpdateRequest.query.filter(CategoryUpdateRequest.denied_approval == False).all()
        print("lukku", cat_updates)
        c = {}

        for cat in cat_updates:
            print(cat.updated_image_url,"lululu")
            c[cat.id] = {"id": cat.id, "category_id": cat.category_id, "category_name": cat.updated_name,"category_img_url":cat.updated_image_url , "category_description" : cat.updated_description, "category_tags": cat.updated_tags}
        return make_response(jsonify(c),200)

    except Exception as e:
        print(f'Error: {str(e)}')  
        return make_response(jsonify({'message' : "Internal Server Error"}), 400)


@app.route('/Approve_update_category/<int:update_id>/<int:c_id>', methods = ['GET'])
def Approve_update_category(update_id, c_id):   
    try: 
        temp_cat = CategoryUpdateRequest.query.filter(CategoryUpdateRequest.id == update_id, CategoryUpdateRequest.category_id == c_id).first()
        c = Category.query.get(c_id)
        if not temp_cat or not c:
            return make_response(jsonify({"message": "Category Not found"}), 404)
        c.c_name = temp_cat.updated_name
        c.c_description = temp_cat.updated_description
        c.c_image_url = temp_cat.updated_image_url
        c.c_tags = temp_cat.updated_tags
        db.session.commit()
        db.session.delete(temp_cat)
        db.session.commit()
        
        return make_response(jsonify({"message": "updated"}), 200)
    except Exception as e:
        print(f'Error: {str(e)}') 
        return make_response(jsonify({'message' : "Internal Server Error"}), 400)

@app.route('/Deny_cat_up_and_send_mail/<int:id>', methods = ['POST'])
def deny_update_category(id):  
    try:
        temp_cat = CategoryUpdateRequest.query.get(id)
        data = request.get_json()
        print("FATI0",data['msg'])
        if not temp_cat:
            print("nnnnnnnnnnnn")
            return make_response(jsonify({"message": "Temporary Category Not found"}), 404)
        temp_cat.denied_approval = True
        temp_cat.denial_reason= str(data['msg'])
        db.session.commit()


        t_name = temp_cat.updated_name
        t_description = temp_cat.updated_description
        t_tags = temp_cat.updated_tags

        c_id = temp_cat.category_id
        c = Category.query.get(c_id)
        c_name = c.c_name
        c_description = c.c_description
        c_tags = c.c_tags

        manager_id = c.c_manager_id
        m = User.query.get(manager_id)
        manager_email = m.email
        manager_name = m.username
        print(manager_email, "moye moye")

        # Sending email notification
        manager_email = manager_email  
        subject = f"Category Update Request Denied for category : {c_name}"
        content_body = render_template_string(
            """
            <html>
            <body style="background: linear-gradient(to right, rgba(234, 11, 11, 0.723), rgba(39, 172, 63, 0.5));">
                <div >
                    <p><h2>Dear {{ manager_name }}</h2>,</p><br>
                    <p><h3>The category update request of category "{{ c_name }}" has been denied.</h3></p>
                </div>
                <table style="width: 100%; border-collapse: collapse;">
                    <tr style="background-image: linear-gradient(to right, rgba(8000, 1000, 8000, 0.9), rgba(4000,100 ,4, 0.5));">
                        <th style="border-bottom: 1px solid #ddd; padding: 8px; text-align: left;">From</th>
                        <th style="border-bottom: 1px solid #ddd; padding: 8px; text-align: left;">To</th>
                    </tr>
                    <tr style="background-image: linear-gradient(to right, rgba(8000, 1000, 8000, 0.9), rgba(4000,100 ,4, 0.5));">
                        <td style="border-bottom: 1px solid #ddd; padding: 8px; text-align: left;">
                            <strong>Name:</strong> {{ c_name }}<br>
                            <strong>Description:</strong> {{ c_description }}<br>
                            <strong>Tags:</strong> {{ c_tags }}<br>
                        </td>
                        <td style="border-bottom: 1px solid #ddd; padding: 8px; text-align: left;">
                            <strong>Name:</strong> {{ t_name }}<br>
                            <strong>Description:</strong> {{ t_description }}<br>
                            <strong>Tags:</strong> {{ t_tags }}<br>
                        </td>
                    </tr>
                </table>
                <p><h3><strong>Reason:</strong> {{ reason }}</h3></p>
                <br>
                <br>
                <p><h3><strong> Regards, Grocery Store Admin 👻</strong></h3></p>
            </body>
            </html>
            """,
            manager_name=manager_name,
            c_name=c_name,
            c_description = c_description,
            c_tags = c_tags,
            t_name = t_name,
            t_description = t_description,
            t_tags = t_tags,
            reason=data['msg'],

        )
        send_message(manager_email, subject, content_body)
        print("momomomoom")
        return make_response(jsonify({"message": "Aproved"}), 200)
    except Exception as e:
        return make_response(jsonify({"message": str(e)}), 500)



@app.route('/delete_category_request/<int:c_id>', methods=['PUT'])
def delete_category_request(c_id):
    try:
        c = Category.query.get(c_id)
        if not c:
            return make_response(jsonify({'message': 'Category does not exist!'}), 404)
        c.delete_request = True
        db.session.commit()
        return make_response(jsonify({'message' : 'Delete request successfully sent to admin'}), 200)
    except Exception as e:
        return make_response(jsonify({"message": str(e)}), 500)


@app.route('/show_cat_delete_req', methods=['GET'])
def show_cat_delete_req():
    try:
        catogeries = Category.query.filter(Category.delete_request == True, Category.c_soft_delete == False).order_by(desc(Category.c_created_at)).all()
        print("lukku", catogeries)
        c = {}

        for cat in catogeries:
            c[cat.c_id] = {"category_id": cat.c_id, "category_name": cat.c_name,"category_img_url":cat.c_image_url , "category_description" : cat.c_description, "category_tags": cat.c_tags}
        return make_response(jsonify(c),200)

    except Exception as e:
        print(f'Error: {str(e)}')  
        return make_response(jsonify({'message' : "Internal Server Error"}), 400)





@app.route('/Denial_del_cat_and_send_mail/<int:c_id>', methods = ['POST'])
def denial_del_cat(c_id):  
    try:
        c = Category.query.get(c_id)
        data = request.get_json()
        print(data['msg'])
        if not c:
            return make_response(jsonify({"message": "Category Not found"}), 404)
        c.delete_request = False
        c.delete_denial_reason= str(data['msg'])
        db.session.commit()

        c_name = c.c_name
        c_description = c.c_description
        c_tags = c.c_tags

        manager_id = c.c_manager_id
        m = User.query.get(manager_id)
        manager_email = m.email
        manager_name = m.username
        print(manager_email, "moye moye")

        # Sending email notification
        manager_email = manager_email  
        subject = f"Category delete Request Denied for category {c_name}"
        content_body = render_template_string(
            """
            <html>
            <body style="background: linear-gradient(to right, rgba(234, 11, 11, 0.723), rgba(39, 172, 63, 0.5));">
                <div >
                    <p><h2>Dear {{ manager_name }},</h2></p><br>
                    <p><h3>The category delete request of category "{{ c_name }}" has been denied.</h3></p>
                </div>
                <table style="width: 100%; border-collapse: collapse;">
                    <tr style="background-image: linear-gradient(to right, rgba(8000, 1000, 8000, 0.9), rgba(4000,100 ,4, 0.5));">
                        <th style="border-bottom: 1px solid #ddd; padding: 8px; text-align: left;">Category Details</th>
                    </tr>
                    <tr style="background-image: linear-gradient(to right, rgba(8000, 1000, 8000, 0.9), rgba(4000,100 ,4, 0.5));">
                        <td style="border-bottom: 1px solid #ddd; padding: 8px; text-align: left;">
                            <strong>Name:</strong> {{ c_name }}<br>
                            <strong>Description:</strong> {{ c_description }}<br>
                            <strong>Tags:</strong> {{ c_tags }}<br>
                        </td>
                    </tr>
                </table>
                <p><h3><strong>Reason:</strong> {{ reason }}</h3></p>
                <br>
                <br>
                <p><h3><strong> Regards, Grocery Store Admin 👻</strong></h3></p>
            </body>
            </html>
            """,
            manager_name=manager_name,
            c_name=c_name,
            c_description = c_description,
            c_tags = c_tags,
            reason=data['msg'],

        )
        send_message(manager_email, subject, content_body)
        print("momomomoom")
        return make_response(jsonify({"message": "Mail sent to manager"}), 200)
    except Exception as e:
        return make_response(jsonify({"message": str(e)}), 500)
##############################################################################################3

@app.route('/add_to_cart/<int:id>/<int:product_id>/<int:quantity>', methods=['POST'])
def add_to_cart(id, product_id, quantity):
    try:
        user = User.query.get(id)
        product = Product.query.get(product_id)

        if user and product:
            # Check if the product is already in the user's cart
            cart_item = CartItem.query.filter_by(user_id=id, product_id=product_id).first()

            if cart_item:
                # If the product is in the cart, adjust the quantity
                cart_item.quantity += quantity
            else:
                # If the product is not in the cart, add it with the specified quantity
                new_cart_item = CartItem(user_id=id, product_id=product_id, quantity=quantity)
                db.session.add(new_cart_item)

            # Check if the product is in stock
            if product.p_count < quantity:
            #product.p_count -= quantity
            #else:
                return make_response(jsonify({"message": "Product is out of stock"}), 400)

            # Commit changes to the database
            db.session.commit()

            return make_response(jsonify({"message": "Product added to cart successfully"}), 200)
        else:
            return make_response(jsonify({"message": "User or Product not found"}), 404)

    except Exception as e:
        return make_response(jsonify({"message": str(e)}), 500)


@app.route('/cart_details/<int:id>', methods=['GET'])
def cart_details(id):
    try:
        user = User.query.get(id)
        items = {}
        for item in user.cart_items:
            price = 0
            p = Product.query.get(item.product_id)
            cat = Category.query.get(p.category_id)

            price =  (p.rate)*(item.quantity)
            items[p.p_id] = {"product_id":p.p_id,"product_name": p.p_name,"product_count": p.p_count,"product_image_url" : p.p_image_url, "rate" : p.rate, "unit" : p.unit,"quantity" : item.quantity, "price" : price, "category_name" : cat.c_name,}
        return make_response(jsonify(items), 200)
    except Exception as e:
        return make_response(jsonify({"message": str(e)}), 500)



@app.route('/remove_from_cart/<int:user_id>/<int:product_id>/<int:quantity>', methods=['DELETE'])
def remove_from_cart(user_id, product_id,quantity):
    try:
        # Assuming you have a User and CartItem model defined in your code
        user = User.query.get(user_id)
        if not user:
            return make_response(jsonify({"message": "User not found"}), 404)
        
        # Get the cart item associated with the provided product_id
        cart_item = CartItem.query.filter_by(user_id=user_id, product_id=product_id).first()
        if not cart_item:
            return make_response(jsonify({"message": "Product not found in the user's cart"}), 404)
        
        p = Product.query.get(product_id)
        #p.p_count += quantity
        # Delete the cart item
        db.session.delete(cart_item)
        db.session.commit()
        
        return make_response(jsonify({"message": "Product removed from cart successfully"}), 200)
    
    except Exception as e:
        return make_response(jsonify({"message": str(e)}), 500)



##############################################################################################################3

#__________________Purchase________________

@app.route('/purchase/<int:id>', methods=['POST'])
def purchase(id):
    try:
        
        user = User.query.get(id)
        if not user:
            return make_response(jsonify({"message": "User not found"}), 404)
        
        
        cart_items = CartItem.query.filter_by(user_id=id).all()

        purchases = []
        total_amount = 0

        for cart_item in cart_items:
            p = Product.query.get(cart_item.product_id)
            rate = p.rate
            purchase = Purchase(
                user_id= id,
                product_id=cart_item.product_id,
                category_id=cart_item.product.category_id,
                timestamp=datetime.now(),
                quantity=cart_item.quantity,
                total_amount= rate * cart_item.quantity
            )
            p.revenue += rate*cart_item.quantity
            p.p_count -= cart_item.quantity
            print("checking some", purchase.timestamp)
            purchases.append(purchase)
            total_amount += purchase.total_amount

            
        
        db.session.bulk_save_objects(purchases)
        db.session.commit()

        for cart_item in cart_items:
            db.session.delete(cart_item)
        db.session.commit()

        return make_response(jsonify({"message" : "Purchase successful"}), 200)
    
    except Exception as e:
        return make_response(jsonify({"message": str(e)}), 500)



####################################################### Manager report  #############################################################################



@app.get('/managerwise_product_details_download_csv/<int:id>')
def managerwise_product_details_download_csv(id):
    
    task = create_managerwise_product_details_csv.delay(id)
    return make_response(jsonify({"task_id"  : task.id }))

@app.get('/managerwise_categories_details_download_csv/<int:id>')
def managerwise_categories_details_download_csv(id):
    
    task = create_managerwise_categories_details_csv.delay(id)
    return make_response(jsonify({"task_id"  : task.id }))

#######################################################################33 Admin Report #######################################3333

@app.get('/All_product_details_download_csv/<int:id>')
def All_product_details_download_csv(id):
    
    task = create_All_product_details_csv.delay(id)
    return make_response(jsonify({"task_id"  : task.id }))


@app.get('/All_categories_details_download_csv/<int:id>')
def All_categories_details_download_csv(id):
    
    task = create_All_categories_details_csv.delay(id)
    return make_response(jsonify({"task_id"  : task.id }))


@app.get('/All_managers_details_download_csv/<int:id>')
def All_managers_details_download_csv(id):
    
    task = create_All_managers_details_csv.delay(id)
    return make_response(jsonify({"task_id"  : task.id }))


#################################################################### user report ##########################################################


@app.get('/user_all_purchases_report_csv/<int:id>')
def user_all_purchases_report_csv(id):
    
    task = create_user_all_purchases_report_csv.delay(id)
    
    return make_response(jsonify({"task_id"  : task.id }))



##################################################################################################33333




@app.route('/check_purchase_history/<int:id>', methods=['GET'])
def check_purchase_history(id):
    u = User.query.get(id)

    purchase_count = len(u.purchases)
    
    if (purchase_count > 0):
        print("kkkkkkkkk", purchase_count)
        return make_response(jsonify({'message': True}), 200)
    else:
        return make_response(jsonify({'message': False}), 404)






####################################################################################################3333
@app.get('/get_csv/<string:task_id>')
def get_csv(task_id):
    res = AsyncResult(task_id)
    if res.ready():
        if isinstance(res.result, str) and os.path.isfile(res.result):
            filename = res.result
            return send_file(filename, as_attachment=True)
        else:
            error_message = str(res.result)
            return make_response(jsonify({"message": error_message}), 404)
    else:
        error_message = str(res.result)
        return make_response(jsonify({"message": error_message}), 404)



################################################################### User Category SEARCH ######################################3

@app.route('/searched_categories', methods=['POST'])
def searched_categories():

    try:
        c_name = request.json.get('c_name')
        c_tags = request.json.get('c_tags')

        categories = {}
        c = []
        if c_name:
            c = Category.query.filter(Category.c_name == c_name, Category.c_visibility == True,  Category.is_approved == True,   Category.c_product_count > 0, Category.c_soft_delete == False).order_by(desc(Category.c_created_at)).all()
        elif c_tags:
            print(c_tags,"LULULU")
            c = Category.query.filter(Category.c_tags == c_tags, Category.c_visibility == True,  Category.is_approved == True,   Category.c_product_count > 0, Category.c_soft_delete == False).order_by(desc(Category.c_created_at)).all()

        for cat in c:
            categories[cat.c_id] = {"category_id" : cat.c_id, "category_name" : cat.c_name, "category_image_url": cat.c_image_url, "category_description" : cat.c_description, "category_tags" : cat.c_tags, "current_no_of_product" : cat.c_product_count}

        return make_response(categories, 200)

    except Exception as e:
        print(f'Error: {str(e)}')  # Log the exception message for debugging
        return make_response(jsonify({'message' : "Internal Server Error"}), 400)

###################################################################### Manager Category_search ####################################################


@app.route('/manager_searched_categories/<int:id>', methods=['POST'])
def manager_searched_categories(id):

    try:
        c_name = request.json.get('c_name')
        c_tags = request.json.get('c_tags')

        categories = {}
        c = []
        if c_name:
            c = Category.query.filter(Category.c_name == c_name,Category.c_manager_id == id, Category.c_soft_delete == False).order_by(desc(Category.c_created_at)).all()
        elif c_tags:
            
            c = Category.query.filter(Category.c_tags == c_tags,Category.c_manager_id == id, Category.c_soft_delete == False).order_by(desc(Category.c_created_at)).all() 

        for cat in c:
            revenue = 0.0
            if len( cat.products) > 0:
                for p in cat.products:
                    revenue += p.revenue

            categories[cat.c_id] = {"category_id" : cat.c_id,"category_name" : cat.c_name, "category_description" : cat.c_description, "category_image_url": cat.c_image_url, "category_tags" : cat.c_tags, "current_no_of_product" : len( cat.products),"category_is_approved" : cat.is_approved,"category_visibility" : cat.c_visibility,"denied_approval" : cat.denied_approval, "current_revenue_generated": revenue}
    

        return make_response(categories, 200)

    except Exception as e:
        print(f'Error: {str(e)}')  # Log the exception message for debugging
        return make_response(jsonify({'message' : "Internal Server Error"}), 400)









###################################################################### user Product search ################################################################################################3

@app.route('/searched_products', methods=['POST'])
def searched_products():
    try:
        p_name = request.json.get('p_name')
        p_rate = request.json.get('p_rate')

        all_products = {}
        pro = []
        if p_name:
            pro = Product.query.filter(Product.p_name == p_name, Product.p_soft_delete == False).order_by(desc(Product.p_created_at)).all()
        elif p_rate is not None and p_rate != -1:
            pro = Product.query.filter(Product.rate <= float(p_rate),Product.p_soft_delete == False).order_by(desc(Product.p_created_at)).all()
        for p in pro:
            out_of_stock = False
            if p.p_count == 0:
                out_of_stock = True
            c_id = p.category_id
            c = Category.query.get(c_id)
            c_name = c.c_name
            

            all_products[p.p_id] = {"product_id": p.p_id,"product_name": p.p_name,"product_image_url" : p.p_image_url, "manufacture_date" : p.manufacture_date, "expiry_date" : p.expiry_date, "rate" : p.rate, "unit" : p.unit, "product_count" : p.p_count,"out_of_stock" : out_of_stock, "category_name" : c_name, "category_id" : p.category_id, "revenue_generated" : p.revenue}
        return make_response(jsonify(all_products), 200)
    except Exception as e:
        print(f'Error: {str(e)}')  # Log the exception message for debugging
        return make_response(jsonify({'message' : "Internal Server Error"}), 400)

########################################################### Manager product search #######################################

@app.route('/manager_searched_products/<int:id>', methods=['POST'])
def manager_searched_products(id):
    try:
        p_name = request.json.get('p_name')
        p_rate = request.json.get('p_rate')

        all_products = {}
        p1 = []
        if p_name:
            p1 = Product.query.filter(Product.p_name == p_name, Product.p_soft_delete == False).order_by(desc(Product.p_created_at)).all()
        elif p_rate is not None and p_rate != -1:
            p1 = Product.query.filter(Product.rate <= float(p_rate),Product.p_soft_delete == False).order_by(desc(Product.p_created_at)).all()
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
        return make_response(jsonify(all_products), 200)
    except Exception as e:
        print(f'Error: {str(e)}')  # Log the exception message for debugging
        return make_response(jsonify({'message' : "Internal Server Error"}), 400)