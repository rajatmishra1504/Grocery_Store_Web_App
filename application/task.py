from celery import shared_task
from .model import *
import flask_excel as excel
from .mail_service import send_message
#from .cache_instance import cache
from jinja2 import Template
from flask import request, jsonify, make_response
from datetime import datetime, timedelta
import os
from sqlalchemy import desc  
################################################################# MANAGER REPORTS #######################################################


@shared_task(ignore_result=False)
def create_managerwise_product_details_csv(id):

    categories = Category.query.filter_by(c_manager_id=id).order_by(desc(Category.c_created_at)).all()
    category_ids = [category.c_id for category in categories]

    
    products = Product.query.filter(Product.category_id.in_(category_ids)).order_by(desc(Product.p_created_at)).all()

    
    pro = [
        [
            product.p_name,
            product.p_category,
            product.rate,
            product.unit,
            product.p_count,
            product.revenue
        ]
        for product in products
    ]

    csv_output = excel.make_response_from_query_sets(
        pro, ["Product_name", "Category", "Rate", "Unit", "No. of product in stock", "Revenue Generated"], "csv", filename="manager_wise_product_details.csv"
    )
    filename = "manager_wise_product_details.csv"

    reports_folder = os.path.join("static", "reports") 
    if not os.path.exists(reports_folder):
        os.makedirs(reports_folder)  

    filepath = os.path.join(reports_folder, filename)  

    with open(filepath, 'wb') as f:
        f.write(csv_output.data)

    return filepath  

@shared_task(ignore_result=False)
def create_managerwise_categories_details_csv(id):

    categories = Category.query.filter_by(c_manager_id=id).order_by(desc(Category.c_created_at)).all()
    c = []
    for cat in categories:
        revenue = 0.0
        for p in cat.products:
            revenue += p.revenue
        c.append([
            cat.c_name,
            cat.c_description,
            cat.c_tags,
            revenue,
            len(cat.c_products)
        ])
    
    csv_output = excel.make_response_from_query_sets(
        c, ["Category_name", "Description", "Tags", "Revenue Generated", "No. of products"], "csv", filename="manager_wise_categories_details.csv"
    )
    filename = "manager_wise_categories_details.csv"

    reports_folder = os.path.join("static", "reports") 
    if not os.path.exists(reports_folder):
        os.makedirs(reports_folder)  

    filepath = os.path.join(reports_folder, filename)  

    with open(filepath, 'wb') as f:
        f.write(csv_output.data)

    return filepath  

####################################################################################################################################################################

################################################################ Admin report #####################################################################################
@shared_task(ignore_result=False)
def create_All_product_details_csv(id):

    categories = Category.query.all()
    category_ids = [category.c_id for category in categories]

    
    products = Product.query.filter(Product.category_id.in_(category_ids)).order_by(desc(Product.p_created_at)).all()

    
    pro = [
        [
            product.p_name,
            product.p_category,
            product.rate,
            product.unit,
            product.p_count,
            product.revenue
        ]
        for product in products
    ]

    csv_output = excel.make_response_from_query_sets(
        pro, ["Product_name", "Category", "Rate", "Unit", "No. of product in stock", "Revenue Generated"], "csv", filename="manager_wise_product_details.csv"
    )
    filename = "All_products_details.csv"

    reports_folder = os.path.join("static", "reports") 
    if not os.path.exists(reports_folder):
        os.makedirs(reports_folder)  

    filepath = os.path.join(reports_folder, filename)  

    with open(filepath, 'wb') as f:
        f.write(csv_output.data)

    return filepath  



@shared_task(ignore_result=False)
def create_All_categories_details_csv(id):

    categories = Category.query.order_by(desc(Category.c_created_at)).all()
    c = []
    for cat in categories:
        revenue = 0.0
        for p in cat.products:
            revenue += p.revenue
        c.append([
            cat.c_name,
            cat.c_description,
            cat.c_tags,
            revenue,
            len(cat.c_products)
        ])
    
    csv_output = excel.make_response_from_query_sets(
        c, ["Category_name", "Description", "Tags", "Revenue Generated", "No. of products"], "csv", filename="manager_wise_categories_details.csv"
    )
    filename = "All_categories_details.csv"

    reports_folder = os.path.join("static", "reports") 
    if not os.path.exists(reports_folder):
        os.makedirs(reports_folder)  

    filepath = os.path.join(reports_folder, filename)  

    with open(filepath, 'wb') as f:
        f.write(csv_output.data)

    return filepath  



@shared_task(ignore_result=False)
def create_All_managers_details_csv(id):

    managers = User.query.filter(User.role_id == 'manager').all()
    m = []
    print(len(managers),"iiiiiiiiiiiiiiiiiiiiiiii")
    for man in managers:
        print(man.username,man.email)
        
    
        m.append([
            man.username,
            man.email,
            man.approved,
            
        ])
    
    csv_output = excel.make_response_from_query_sets(
        m, ["Manager_name", "Email", "Licensed"], "csv", filename="All_managers_details.csv"
    )
    filename = "All_managers_details.csv"

    reports_folder = os.path.join("static", "reports") 
    if not os.path.exists(reports_folder):
        os.makedirs(reports_folder)  

    filepath = os.path.join(reports_folder, filename)  

    with open(filepath, 'wb') as f:
        f.write(csv_output.data)

    return filepath  






@shared_task(ignore_result=False)
def create_user_all_purchases_report_csv(id):
    user = User.query.get(int(id))
    purchases = user.purchases
    

    p = []
    for pur in purchases:
        product = Product.query.get(pur.product_id)
        category = Category.query.get(pur.category_id)

        p.append([
            product.p_name,
            category.c_name,
            pur.timestamp,
            pur.quantity,
            pur.total_amount,
        ])
    
    csv_output = excel.make_response_from_query_sets(
        p, ["Product_name", "Category", "Purchased date", "Quantity", "Bill amount"], "csv", filename="manager_wise_categories_details.csv"
    )
    filename = "All_purchases_report_details.csv"

    reports_folder = os.path.join("static", "reports") 
    if not os.path.exists(reports_folder):
        os.makedirs(reports_folder)  

    filepath = os.path.join(reports_folder, filename)  

    with open(filepath, 'wb') as f:
        f.write(csv_output.data)

    return filepath  

############################################################################################## Mail ################################################3333

@shared_task(ignore_result=True)
def purchase_remainder():
    users = User.query.filter_by(role_id = "normal_user").all()
    # Defining the cutoff time for 'not purchased anything recently'
    cutoff_time = datetime.now() - timedelta(days=1) 

    # Querying users who haven't made any purchases recently
    users_inactive = User.query.filter_by(role_id = "normal_user").outerjoin(Purchase).filter(
        (Purchase.timestamp < cutoff_time) | (Purchase.timestamp == None)  # Check for no purchases or older purchases
    ).distinct()
    if users_inactive:
        for user in users_inactive:
            # Composing alert message
            print("mil gya dead user", user.username)
            subject = "Reminder: Make a Purchase!"
            message = f"Hi {user.username}! It seems you haven't made any recent purchases. Check out our products and grab amazing deals!"
            
            # Sending alert using preferred method (SMS, email, Google Chat)
            send_message(user.email, subject, message)  # Adjust based on chosen method


        return make_response(jsonify({"message" : "ok"}), 200)
     

@shared_task(ignore_result=True)
def monthly_report_user():
    users = User.query.filter_by(role_id="normal_user").all()

    if users:
        for user in users:
            id = user.id
            email = user.email
            username = user.username
            purchases = user.purchases

            subject = "Monthly_report"
                    
            with open('./templates/test.html', 'r') as f:
                template = Template(f.read())

                # Now send the message including image attachments associated with p_id
                send_message(
                    user.email,
                    subject,
                    template.render(
                        id=user.id,
                        email=user.email,
                        purchases=purchases,
                          
                    )
                )

        return make_response(jsonify({"message": "ok"}), 200)
