# This is the main entry point of the application which has parameters for controlling the installation
# of the application itself and its components 

from flask import Flask, render_template, request, redirect, url_for, jsonify
from datetime import datetime
from werkzeug.utils import secure_filename
import os
import time
import threading
from license_plate_detection import main  # Import the main function

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = 'static/uploads'

if not os.path.exists(app.config['UPLOAD_FOLDER']):
    os.makedirs(app.config['UPLOAD_FOLDER'])

progress_tracker = {}

def long_running_process(task_id, file_path):
    try:
        progress_tracker[task_id] = {'progress': 0}
        
        progress_tracker[task_id]['progress'] = 10  
        detected_plate = main(image_path=file_path)
        
        for i in range(2, 11):  
            time.sleep(1)  
            progress_tracker[task_id]['progress'] = i * 10  

        progress_tracker[task_id] = {'progress': 100, 'license_plate': detected_plate}  
    except Exception as e:
        print(f"Error during processing: {e}")
        progress_tracker[task_id] = {'progress': -1, 'license_plate': 'Error'}

@app.route('/')
def home():
    return render_template('home.html')

@app.route('/form', methods=['GET', 'POST'])
def form():
    if request.method == 'POST':
        toll_name = request.form['toll_name']
        place = request.form['place']
        vehicle_type = request.form['vehicle_type']
        uploaded_file = request.files['vehicle_image']

        if uploaded_file and uploaded_file.filename != '':
            filename = secure_filename(uploaded_file.filename)
            file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            uploaded_file.save(file_path)

            task_id = f"{filename}-{int(time.time())}"
            progress_tracker[task_id] = 0

            threading.Thread(target=long_running_process, args=(task_id, file_path)).start()

            return redirect(
                url_for(
                    'processing',
                    toll_name=toll_name,
                    place=place,
                    vehicle_type=vehicle_type,
                    filename=filename,
                    task_id=task_id
                )
            )
    return render_template('form.html')

@app.route('/processing')
def processing():
    toll_name = request.args.get('toll_name')
    place = request.args.get('place')
    vehicle_type = request.args.get('vehicle_type')
    filename = request.args.get('filename')
    task_id = request.args.get('task_id')

    return render_template('processing.html', toll_name=toll_name, place=place, vehicle_type=vehicle_type, filename=filename, task_id=task_id)

@app.route('/check_progress/<task_id>')
def check_progress(task_id):
    task_info = progress_tracker.get(task_id, {'progress': 0, 'license_plate': 'Not Found'})

    if isinstance(task_info, int):
        task_info = {'progress': task_info, 'license_plate': 'Not Found'}

    progress = task_info.get('progress', 0)
    license_plate = task_info.get('license_plate', 'Not Found')
    return jsonify({"progress": progress, "license_plate": license_plate})

@app.route('/bill')
def bill():
    toll_name = request.args.get('toll_name')
    place = request.args.get('place')
    vehicle_type = request.args.get('vehicle_type')
    license_number = request.args.get('license_number', 'Not Found')

    return render_template(
        'bill.html',
        toll_name=toll_name,
        place=place,
        vehicle_type=vehicle_type,
        license_number=license_number,
        date=datetime.now().strftime('%Y-%m-%d'),
        time=datetime.now().strftime('%H:%M:%S'),
    )

if __name__ == '__main__':
    app.run(debug=True)
