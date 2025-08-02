from flask import Flask, request, jsonify, render_template
from dicom_converter import create_dicom_image
import os

app = Flask(__name__)
UPLOAD_FOLDER = "uploads"
if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)

@app.route("/")
def index():
    return render_template("receiver_form.html")

@app.route("/upload", methods=["POST"])
def upload():
    try:
        # Collect form data
        patient_data = {
            "name": request.form["name"],
            "age": request.form["age"],
            "id": request.form["id"],
            "description": request.form["description"]
        }
        # Save the uploaded file
        image = request.files["image"]
        image_path = os.path.join(UPLOAD_FOLDER, image.filename)
        image.save(image_path)
        
        # Create the DICOM file
        dicom_path = create_dicom_image(patient_data)

        # Only send success message to the frontend
        return jsonify({"message": "Data submitted successfully!"}), 200

    except Exception as e:
        print("Error:", str(e))
        return jsonify({"error": str(e)}), 500

if __name__ == "__main__":
    app.run(debug=True)

