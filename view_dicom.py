import pydicom
import matplotlib.pyplot as plt

# Load the DICOM file
dicom_file_path = "uploads/patient_image.dcm"  # Path to your .dcm file
ds = pydicom.dcmread(dicom_file_path)

# Display the image using Matplotlib
plt.imshow(ds.pixel_array, cmap=plt.cm.gray)
plt.title(f"Patient Name: {ds.PatientName}")
plt.axis('off')  # Hide axes for a clean view
plt.show()

# Optional: Print metadata
print("DICOM Metadata:")
print(ds)

