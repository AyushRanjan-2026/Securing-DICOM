import numpy as np
import pydicom
from pydicom.dataset import Dataset, FileMetaDataset
from pydicom.uid import ExplicitVRLittleEndian, generate_uid

def create_dicom_image(patient_data):
    file_name = "uploads/patient_image.dcm"

    # Create File Meta Information
    file_meta = FileMetaDataset()
    file_meta.TransferSyntaxUID = ExplicitVRLittleEndian
    file_meta.MediaStorageSOPClassUID = generate_uid()  # Generate unique SOP Class UID
    file_meta.MediaStorageSOPInstanceUID = generate_uid()  # Generate unique SOP Instance UID

    # Create the DICOM dataset
    dcm = Dataset()
    dcm.file_meta = file_meta

    # Add Patient Information
    dcm.PatientName = patient_data["name"]
    dcm.PatientID = patient_data["id"]
    dcm.PatientAge = patient_data["age"]
    dcm.StudyDescription = patient_data["description"]

    # Add Pixel Data (Placeholder for image conversion)
    pixel_array = np.random.randint(0, 255, (256, 256), dtype=np.uint8)
    dcm.PixelData = pixel_array.tobytes()

    # Set Image Properties
    dcm.Rows = pixel_array.shape[0]
    dcm.Columns = pixel_array.shape[1]
    dcm.SamplesPerPixel = 1
    dcm.PhotometricInterpretation = "MONOCHROME2"
    dcm.BitsAllocated = 8
    dcm.BitsStored = 8
    dcm.HighBit = 7
    dcm.PixelRepresentation = 0

    # Write the DICOM file
    pydicom.filewriter.dcmwrite(file_name, dcm, write_like_original=False)
    print(f"DICOM file '{file_name}' created.")
    return file_name

