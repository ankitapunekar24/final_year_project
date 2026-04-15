import os
from flask import Flask, render_template, flash, redirect, url_for, session, logging, request, session, jsonify
from flask_sqlalchemy import SQLAlchemy
from werkzeug.utils import secure_filename,send_from_directory

from flask import Flask, render_template, request, redirect, url_for
from werkzeug.utils import secure_filename
import re
import re
import time
import warnings
warnings.filterwarnings('ignore')

ALLOWED_EXTENSIONS = ['csv', 'xlsx', 'tsv', 'png', 'jpg', 'jpeg']

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///database.db'
db = SQLAlchemy(app)
app.secret_key = "m4xpl0it"

# Define the directory to store uploaded datasets
UPLOAD_FOLDER = 'uploaded_datasets'
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['ALLOWED_EXTENSIONS'] = {'png', 'jpg', 'jpeg', 'gif','csv', 'xlsx', 'tsv', 'png', 'jpg', 'jpeg'}

# Ensure the upload folder exists
os.makedirs(UPLOAD_FOLDER, exist_ok=True)


def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in app.config['ALLOWED_EXTENSIONS']


class user(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80))
    email = db.Column(db.String(120))
    password = db.Column(db.String(80))


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/user")
def index_auth():
    return render_template("index_auth.html")

 

# @app.route('/<path:path>')
# def getStaticFiles(path):
#     print(path)
#     return send_from_directory(os.curdir, path)



# @app.route("/stylegan")
# def stylegan():
#     output_img= stylegen_generator.generate()
#     return render_template('stylegan.html',data = {'img':output_img})


@app.route("/algorithm")
def algorithm():

    return render_template('algorithm.html')

@app.route("/upload")
def upload():

    return render_template('upload.html')




@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        uname = request.form["uname"]
        passw = request.form["passw"]

        login = user.query.filter_by(username=uname, password=passw).first()
        if login is not None:
            return redirect(url_for("index_auth"))
    return render_template("login.html")


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        uname = request.form['uname']
        mail = request.form['mail']
        passw = request.form['passw']

        register = user(username=uname, email=mail, password=passw)
        db.session.add(register)
        db.session.commit()

        return redirect(url_for("login"))
    return render_template("register.html")

import io
import base64
from PIL import Image
from YoloImageBased import detect

@app.route('/process', methods=['POST'])
def process_image():
    # Get the uploaded image
    uploaded_image = request.files['input_image']

    input_image = request.files['input_image']
 
    input_filename = secure_filename(input_image.filename)
 
    input_path = os.path.join(app.config['UPLOAD_FOLDER'], input_filename)
 
    # Save the uploaded image to disk
    input_image.save(input_path)
    
    processed_image_path, predicted_class = detect(input_path)
  
    # Load the processed image
    with open(processed_image_path, 'rb') as img_file:
        processed_image_data = img_file.read()

    # Convert the processed image to base64
    processed_image_base64 = base64.b64encode(processed_image_data).decode('utf-8')

    if predicted_class == "":
        predicted_class = "<h4>Fabric seems like ✅ perfect.</h4>"
    else:
        predicted_class = "<h4>Fabric seems like 🚨 defected.</h4>"

    # Return the processed image as base64 string along with the predicted class
    return jsonify({'processed_image': processed_image_base64, 'predicted_class': predicted_class})



def convert_to_base64(image):
    # Convert the image to byte array
    img_byte_array = io.BytesIO()
    image.save(img_byte_array, format='JPEG')
    
    # Encode the byte array to base64 string
    img_base64 = base64.b64encode(img_byte_array.getvalue()).decode('utf-8')
    
    return img_base64



if __name__ == "__main__":
    db.create_all()
    app.run(debug=True, port=3000)
