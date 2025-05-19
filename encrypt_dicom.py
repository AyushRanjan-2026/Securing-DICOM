import pydicom
from ecies_kem import encrypt, decrypt
import matplotlib.pyplot as plt
import numpy as np
import hashlib
from PIL import Image
import os


def calculate_hash(data):
    """Calculate the SHA256 hash of the data."""
    return hashlib.sha256(data).hexdigest()


def show_image(data, title):
    """Helper function to display an image."""
    plt.imshow(data, cmap="gray")
    plt.title(title)
    plt.axis("off")
    plt.show()


def encrypt_dicom(dicom_path):
    # Load the DICOM file
    dcm = pydicom.dcmread(dicom_path)

    # Extract pixel data
    plain_pixel_data = dcm.PixelData
    original_hash = calculate_hash(plain_pixel_data)
    print(f"Original Pixel Data Hash: {original_hash}")
    print(f"Original Pixel Data Size: {len(plain_pixel_data)} bytes")

    # Display the original image
    original_image = np.frombuffer(plain_pixel_data, dtype=np.uint8).reshape((dcm.Rows, dcm.Columns))
    show_image(original_image, "Original Image (Submitted by Sender)")

    # Encrypt pixel data
    encrypted_data = encrypt(plain_pixel_data)

    # Validate encrypted_data structure
    if isinstance(encrypted_data, dict):
        cipher_text = encrypted_data.get("cipher_text", b"")
        key = encrypted_data.get("key", b"")
        iv = encrypted_data.get("iv", b"")
    else:
        raise ValueError("Unexpected format from encrypt function. Expected a dictionary.")

    print("\n--- Encryption Process ---")
    print("Encryption successful.")
    print(f"Encrypted Data (First 50 Bytes): {cipher_text[:50]}")
    print(f"Encryption Key: {key}")
    print(f"IV (Initialization Vector): {iv}")

    # Save the encrypted DICOM data to a file
    dcm.PixelData = cipher_text
    encrypted_path = dicom_path.replace(".dcm", "_encrypted.dcm")
    dcm.save_as(encrypted_path)
    print(f"\nEncrypted DICOM saved at: {encrypted_path}")

    return encrypted_data, original_hash, encrypted_path, original_image


def decrypt_dicom(encrypted_data, dicom_path, original_hash, original_image):
    # Load the original DICOM file
    dcm = pydicom.dcmread(dicom_path)

    # Decrypt the pixel data
    print("\n--- Decryption Process ---")
    decrypted_pixel_data = decrypt(encrypted_data)
    print("Decryption successful.")

    # Verify the decrypted data matches the original data
    decrypted_hash = calculate_hash(decrypted_pixel_data)
    print(f"Decrypted Pixel Data Hash: {decrypted_hash}")
    if decrypted_hash == original_hash:
        print("Verification successful: Decrypted data matches the original data.")
    else:
        print("Verification failed: Decrypted data does not match the original data.")
        return

    # Save decrypted pixel data back to the DICOM file
    dcm.PixelData = decrypted_pixel_data

    # Convert decrypted pixel data to image
    decrypted_image = np.frombuffer(decrypted_pixel_data, dtype=np.uint8).reshape((dcm.Rows, dcm.Columns))

    # Display both images for verification
    plt.figure(figsize=(10, 5))
    plt.subplot(1, 2, 1)
    plt.imshow(original_image, cmap="gray")
    plt.title("Original Image (Submitted)")
    plt.axis("off")

    plt.subplot(1, 2, 2)
    plt.imshow(decrypted_image, cmap="gray")
    plt.title("Decrypted Image")
    plt.axis("off")
    plt.tight_layout()
    plt.show()

    print("\nProcess completed successfully!")

    # Save the decrypted image as a DICOM file with the suffix '_decrypted'
    decrypted_dicom_path = dicom_path.replace(".dcm", "_decrypted.dcm")  # DICOM format
    dcm.save_as(decrypted_dicom_path)  # Save as DICOM

    print(f"Decrypted DICOM saved at: {decrypted_dicom_path}")

    return decrypted_image


def display_original_image(image_path):
    """Display the original image (non-DICOM) provided."""
    if os.path.exists(image_path):
        img = Image.open(image_path)
        plt.imshow(img)
        plt.title("Received Image")
        plt.axis("off")
        plt.show()
    else:
        print(f"Image not found at {image_path}")


if __name__ == "__main__":
    dicom_path = "uploads/patient_image.dcm"  # Path to the uploaded DICOM file
    image_path = "/Users/ayushranjan/Desktop/HID/uploads/Head Injury.jpg"  # Path to the additional original image

    try:
        # Encrypt the DICOM file
        encrypted_data, original_hash, encrypted_path, original_image = encrypt_dicom(dicom_path)

        # Decrypt and verify the DICOM file
        decrypt_dicom(encrypted_data, dicom_path, original_hash, original_image)

        # Display the original image (non-DICOM)
        display_original_image(image_path)
    except Exception as e:
        print(f"An error occurred: {e}")
