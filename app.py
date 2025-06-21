from flask import Flask, render_template, request, redirect, flash, url_for
from flask_cors import CORS
from flask_restful import Api, Resource, reqparse


from flask_cors import CORS #CROS = Cross origin resource sharing
from application.model import * #Importing everything from models
from config import DevelopmentConfig
from application.auth import *
from application.resources import *
from application.worker import celery_init_app
from application.cache_instance import cache

from celery.schedules import crontab
from application.task import purchase_remainder
from application.task import monthly_report_user


import os
import uuid
import datetime
import matplotlib
matplotlib.use('Agg')#from matplotlib.backends.backend_agg import FigureCanvasAgg as FigureCanvas
from matplotlib.figure import Figure
import matplotlib.pyplot as plt

import numpy as np

import io

import flask_excel as excel
#________________________________________________________
from flask_jwt_extended import create_access_token
from flask_jwt_extended import get_jwt_identity
from flask_jwt_extended import jwt_required
from flask_jwt_extended import JWTManager


#from datetime import datetime, timedelta




# Initialize app

def create_app():

    app = Flask(__name__)

    #configuration
    app.config.from_object(DevelopmentConfig)

    # Intialising the SQLAlchemy object with flask app
    db.init_app(app)

    api.init_app(app)

    excel.init_excel(app)

    with app.app_context():
        import application.views


    return app

app = create_app()

cache.init_app(app)

celery_app = celery_init_app(app)

@app.after_request
def clear_cache(response):
    if request.method != 'GET':
        cache.clear()  # Assuming 'cache' is defined somewhere

    return response

@celery_app.on_after_configure.connect
def send_purchase_remainder(sender, **kwargs):
    sender.add_periodic_task(
        crontab(minute='*/1'),
        #crontab(hour = 19, minute=39),
        purchase_remainder.s(),
    )

@celery_app.on_after_configure.connect
def send_email(sender, **kwargs):
    sender.add_periodic_task(
        crontab(minute='*/2'),
        #crontab(0, 0, day_of_month='1'),
        monthly_report_user.s(),
    )


####################################################################################

# Setup the Flask-JWT-Extended extension
app.config["JWT_SECRET_KEY"] = "zaqwsxcderfvbgtyhnmjuik"  # Change this!
jwt = JWTManager(app)

# _______________--------CONFIGURATION---------____________--
app.config['JWT_ACCESS_TOKEN_EXPIRES'] = timedelta(hours=1)  # Token exp

# using secret_key for encrypting session cookie and for securing data in flask application

JWT_TOKEN_LOCATION = ["headers"]

#######################################################################################


#setting URI for SQLite database
#app.config['SQLALCHEMY_DATABASE_URI'] = "sqlite:///l.sqlite3"




#Intialisig the API object with flask app

#api=Api(app)
CORS(app)
#api.init_app(app)



app.app_context().push()


         


            
#############################################################################################################################################################################################
if __name__ == "__main__":
    app.run(debug = True)

