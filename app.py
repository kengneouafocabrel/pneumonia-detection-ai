from flask import Flask, render_template, request, jsonify, session
from keras.api.models import load_model
from keras.api.preprocessing.image import img_to_array
from PIL import Image
import numpy as np
import mysql.connector
import os
import logging
import re

from flask import Flask, render_template, request, redirect, url_for, jsonify
from mysql.connector import connect  

app = Flask(__name__)
logging.basicConfig(level=logging.INFO)
app.secret_key = 'your-secret-key'
# Connect to the MySQL database
db_connection = mysql.connector.connect(
    host="localhost",  # Change this to your MySQL host
    user="root",       # Change this to your MySQL username
    password="",       # Change this to your MySQL password
    database="pneumonia_detection"  # Change this to your MySQL database name
)

# Check if the connection is successful
if db_connection.is_connected():
    print("Connecter avec MySQL database")

# Create a cursor object to interact with the database
cursor = db_connection.cursor()

# Check if the column exists before trying to add it
cursor.execute("""
    SELECT COUNT(*)
    FROM information_schema.columns
    WHERE table_name = 'patients' AND column_name = 'result'
""")
result = cursor.fetchone()[0]

if not result:
    # Alter the patients table to include the result column
    cursor.execute("""
        ALTER TABLE patients
        ADD COLUMN result VARCHAR(10)
    """)
    db_connection.commit()  # Commit the changes



# Commit changes and close cursor and connection
db_connection.commit()
cursor.close()
db_connection.close()

# Load the trained model
model = load_model('pneumonia_keras.keras')

@app.before_request
def before_request():
    allowed_routes = ['login', 'static']  # List of routes accessible without login
    if 'username' not in session and request.endpoint not in allowed_routes:
        return redirect(url_for('login'))


@app.route('/')
def index():
    if 'username' in session:
        # Fetch patient data from the database
        db_connection = mysql.connector.connect(
            host="localhost",
            user="root",
            password="",
            database="pneumonia_detection"
        )
        cursor = db_connection.cursor()

        cursor.execute("SELECT * FROM patients")
        patients_data = cursor.fetchall()

        cursor.close()
        db_connection.close()
        return render_template('index.html', patients_data=patients_data, username= session['username'])
    else:

        return render_template('index.html', patients_data=patients_data)


# Add route for admin index
@app.route('/admin/index')
def admin_index():
    if 'username' in session:
        if session['account'] == 'TOP MANAGER':
            # Fetch patient data from the database
            db_connection = mysql.connector.connect(
                host="localhost",
                user="root",
                password="",
                database="pneumonia_detection"
            )
            
            
            cursor = db_connection.cursor()

            # Fetch total number of patients
            cursor.execute("SELECT COUNT(*) FROM patients")
            total_patients = cursor.fetchone()[0]

            # Fetch total number of patients with results 'Pneumonia'
            cursor.execute("SELECT COUNT(*) FROM patients WHERE result='Pneumonia'")
            total_pneumonia = cursor.fetchone()[0]

            # Fetch total number of patients with results 'Normal'
            cursor.execute("SELECT COUNT(*) FROM patients WHERE result='Normal'")
            total_normal = cursor.fetchone()[0]

            # Fetch total number of users
            cursor.execute("SELECT COUNT(*) FROM users")
            total_users = cursor.fetchone()[0]
            
            cursor.execute("SELECT * FROM patients LIMIT 10")
            patients_data = cursor.fetchall()
            
            # Fetch the daily count of Pneumonia and Normal cases
            cursor.execute("""
                SELECT DATE(created_at) as date, 
                    SUM(CASE WHEN result = 'PNEUMONIA' THEN 1 ELSE 0 END) as pneumonia_count,
                    SUM(CASE WHEN result = 'NORMAL' THEN 1 ELSE 0 END) as normal_count
                FROM patients
                GROUP BY DATE(created_at)
                ORDER BY DATE(created_at)
            """)
            daily_results = cursor.fetchall()

            cursor.close()
            db_connection.close()
            
             # Prepare data for the chart
            dates = [row[0].strftime('%Y-%m-%d') for row in daily_results]
            pneumonia_counts = [row[1] for row in daily_results]
            normal_counts = [row[2] for row in daily_results]
            
            # Fetch patient data and render admin index page
            return render_template('admin/index.html', total_patients=total_patients, 
                                   total_pneumonia=total_pneumonia, total_normal=total_normal, 
                                   total_users=total_users, patients_data=patients_data,dates=dates,
                                   pneumonia_counts=pneumonia_counts,
                                   normal_counts=normal_counts, username=session['username'], current_path=request.path)
        else:
            # Redirect to login with error message
            return redirect(url_for('login', error="Access Denied. You are not a TOP MANAGER."))
    else:
        return redirect(url_for('login'))
    

@app.route('/admin/allusers')
def all_users():
    if request.method == 'POST':
        username = request.form['username']
        email= request.form['email']
        password = request.form['password']
        account = request.form['account']
        
        
    if 'username' in session:
        if session['account'] == 'TOP MANAGER':
            # Fetch user data from the database
            db_connection = mysql.connector.connect(
                host="localhost",
                user="root",
                password="",
                database="pneumonia_detection"
            )
            cursor = db_connection.cursor()

            cursor.execute("SELECT ID, username, email, password, account FROM users")
            users_data = cursor.fetchall()

            cursor.close()
            db_connection.close()
            return render_template('admin/allusers.html', users_data=users_data, username=session['username'], current_path=request.path)
        else:
            return redirect(url_for('login', error="Access Denied. You are not a TOP MANAGER."))
    else:
        return redirect(url_for('login'))

@app.route('/admin/adduser',methods=['GET', 'POST'] )
def add_user():
    if 'username' in session:
        if session['account'] == 'TOP MANAGER':
            # Fetch user data from the database
           if request.method == 'POST':
            username = request.form['username']
            email= request.form['email']
            password = request.form['password']
            account = request.form['account']
            
            db_connection = mysql.connector.connect(
                host="localhost",
                user="root",
                password="",
                database="pneumonia_detection"
            )
            
            cursor = db_connection.cursor()
            cursor.execute("""
        INSERT INTO users (username, email, password, account)
        VALUES (%s, %s, %s, %s)
    """, (username, email, password, account))
            
            db_connection.commit()
            cursor.close()
            db_connection.close()
            
            return redirect(url_for('all_users'))
        
           return render_template('admin/adduser.html', username=session['username'], current_path=request.path)
        else:
           return redirect(url_for('login', error="Access Denied. You are not a TOP MANAGER."))
        
    else:
        return redirect(url_for('login'))
    
    

@app.route('/admin/allpatients')
def all_patients():
    if 'username' in session:
        if session['account'] == 'TOP MANAGER':
            # Fetch user data from the database
            db_connection = mysql.connector.connect(
                host="localhost",
                user="root",
                password="",
                database="pneumonia_detection"
            )
            cursor = db_connection.cursor()

            cursor.execute("SELECT id, username, email FROM users")
            users_data = cursor.fetchall()
            cursor.execute("SELECT * FROM patients")
            patients_data = cursor.fetchall()

            cursor.close()
            db_connection.close()
            return render_template('admin/allpatients.html',patients_data=patients_data, users_data=users_data, username=session['username'], current_path=request.path)
        else:
            return redirect(url_for('login', error="Access Denied. You are not a TOP MANAGER."))
    else:
        return redirect(url_for('login'))    
    
@app.route('/patients')
def patients():
    if 'username' in session:
        if session['account'] == 'RADIOLOGIST':
            # Fetch user data from the database
            db_connection = mysql.connector.connect(
                host="localhost",
                user="root",
                password="",
                database="pneumonia_detection"
            )
            cursor = db_connection.cursor()

            cursor.execute("SELECT id, username, email FROM users")
            users_data = cursor.fetchall()
            cursor.execute("SELECT * FROM patients")
            patients_data = cursor.fetchall()

            cursor.close()
            db_connection.close()
            return render_template('patients.html',patients_data=patients_data, users_data=users_data, username=session['username'], current_path=request.path)
        else:
            return redirect(url_for('login', error="Access Denied."))
    else:
        return redirect(url_for('login'))


# defining login route parameters
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        email= request.form['email']
        password = request.form['password']
        account = request.form['account']

        # Fetch user data from the database
        db_connection = mysql.connector.connect(
            host="localhost",
            user="root",
            password="",
            database="pneumonia_detection"
        )
        cursor = db_connection.cursor()

        cursor.execute('SELECT * FROM users WHERE username = %s AND email= %s AND password = %s AND account= %s', (username, email,  password, account))
        user = cursor.fetchone()
        cursor.execute("SELECT * FROM patients")
        patients_data = cursor.fetchall()

        cursor.close()
        db_connection.close()

        if user:
            session['username'] = username
            session['account'] = account

            if account == 'TOP MANAGER':
                return redirect(url_for('admin_index'))
            else:  # Assuming 'RADIOLOGIST' or another role
                return redirect(url_for('index'))
        else:
            return render_template('login.html', error='user not recognize by the system')

    return render_template('login.html')


#delete users
@app.route('/delete_patient', methods=['POST'])
def delete_patient():
    if 'username' in session and session['account'] == 'RADIOLOGIST':
        patient_id= request.form.get("patient_id")
        
        # Fetch user data from the database
        db_connection = mysql.connector.connect(
            host="localhost",
            user="root",
            password="",
            database="pneumonia_detection"
        )
        cursor = db_connection.cursor()
        
        cursor.execute("DELETE FROM patients WHERE id = %s", (patient_id,))
        db_connection.commit()
        
        cursor.close()
        db_connection.close()
        
        return jsonify({'message': 'patient deleted successfully'})
    else:
        return jsonify({'message':'Unauthorized access'})

#delete users
@app.route('/delete_users', methods=['POST'])
def delete_users():
    if 'username' in session and session['account'] == 'TOP MANAGER':
        user_id= request.form.get("user_id")
        
        # Fetch user data from the database
        db_connection = mysql.connector.connect(
            host="localhost",
            user="root",
            password="",
            database="pneumonia_detection"
        )
        cursor = db_connection.cursor()
        
        cursor.execute("DELETE FROM users WHERE id = %s", (user_id,))
        db_connection.commit()
        
        cursor.close()
        db_connection.close()
        
        return jsonify({'message': 'user deleted successfully'})
    else:
        return jsonify({'message':'Unauthorized access'})


# logout of index
@app.route('/logout')
def logout():
    session.pop('username', None)
    session.pop('account', None)
    return redirect(url_for('login'))


@app.route('/upload', methods=['POST'])
def upload():
    logging.info("Received upload request")
    try:
        full_name = request.form['fullName']
        dob = request.form['dob']
        gender = request.form['gender']
        phone = request.form['phone']
        email = request.form['email']
        address = request.form['address']
        
        logging.info(f"Form data - Full Name: {full_name}, DOB: {dob}, Gender: {gender}, Phone: {phone}, Email: {email}, Address: {address}")

        # Handle the file upload
        if 'file' not in request.files:
            logging.error("No file part in the request")
            return "No file part", 400
        file = request.files['file']
        if file.filename == '':
            logging.error("aucun fichier selectionner")
            return "No selected file", 400

        # Save the file temporarily
        temp_filename = "temp.jpg"
        file.save(temp_filename)
        logging.info(f"File saved as {temp_filename}")

        # Perform your image processing and diagnosis here
        result = process_image(temp_filename)
        logging.info(f"Résultat du diagnostic: {result}")

        # Move the image to the appropriate folder based on the result
        final_path = move_image(temp_filename, result, full_name)
        logging.info(f"File moved to {final_path}")

        save_patient_info(full_name, dob, gender, phone, email, address, result)

        return jsonify({'result': result})
    except KeyError as e:
        logging.error(f"Missing form data: {str(e)}")
        return f"Missing form data: {str(e)}", 400
    except Exception as e:
        logging.error(f"Error: {str(e)}")
        return str(e), 500
    
def sanitize_filename(name):
    return re.sub(r'[^a-zA-Z0-9_-]', '_', name)

def move_image(temp_filename, result, full_name):
    sanitized_name = sanitize_filename(full_name)
    extension = os.path.splitext(temp_filename)[1]
    new_filename = f"{sanitized_name}{extension}"
    
    if result == "NORMAL":
        target_dir = os.path.join("new_model_images", "NORMAL")
    else:
        target_dir = os.path.join("new_model_images", "PNEUMONIA")
    
    # Create the directory if it doesn't exist
    if not os.path.exists(target_dir):
        os.makedirs(target_dir)
    
    target_path = os.path.join(target_dir, new_filename)
    
    if os.path.exists(target_path):
        os.remove(target_path)
    
    os.rename(temp_filename, target_path)
    return target_path

def process_image(filename):
    img_width, img_height = 150, 150
    
    img = Image.open(filename)
    img = img.resize((img_width, img_height), resample=Image.Resampling.LANCZOS)
    img = img_to_array(img)
    img = np.expand_dims(img, axis=0)
    img = img / 255.0
    
    prediction = model.predict(img)
    
    if prediction[0][0] >= 0.7:
        return 'PNEUMONIA'
    else:
        return 'NORMAL'

def save_patient_info(full_name, dob, gender, phone, email, address, result):
    db_connection = mysql.connector.connect(
        host="localhost",
        user="root",
        password="",
        database="pneumonia_detection"
    )
    cursor = db_connection.cursor()

    cursor.execute("SELECT * FROM patients WHERE full_name= %s AND dob= %s AND gender= %s AND phone = %s AND email= %s AND address= %s", (full_name, dob, gender, phone, email, address))
    existing_patient= cursor.fetchone()
    
    if existing_patient:
        #update record of existing patient
        cursor.execute("UPDATE patients SET result= %s WHERE id = %s", (result, existing_patient[0]))
    else: 
        # Insert patient information and result of X-ray image scanning into the database
        cursor.execute("""INSERT INTO patients (full_name, dob, gender, phone, email, address, result)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
            """, (full_name, dob, gender, phone, email, address, result))

    db_connection.commit()
    cursor.close()
    db_connection.close()
    
def save_user_info(full_name, dob, gender, phone, email, address, result):
    db_connection = mysql.connector.connect(
        host="localhost",
        user="root",
        password="",
        database="pneumonia_detection"
    )
    cursor = db_connection.cursor()

    # Insert patient information and result of X-ray image scanning into the database
    cursor.execute("""
        INSERT INTO patients (full_name, dob, gender, phone, email, address, result)
        VALUES (%s, %s, %s, %s, %s, %s, %s)
    """, (full_name, dob, gender, phone, email, address, result))

    db_connection.commit()
    cursor.close()
    db_connection.close()


if __name__ == '__main__':
    app.run(debug=True)