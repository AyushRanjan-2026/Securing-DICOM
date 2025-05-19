from cryptography.hazmat.primitives.kdf.hkdf import HKDF
from cryptography.hazmat.primitives.hashes import SHA256
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.hazmat.primitives.asymmetric.utils import encode_dss_signature, decode_dss_signature
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.backends import default_backend
import os

# Generate an EC private key (used for encryption/decryption)
private_key = ec.generate_private_key(ec.SECP256R1(), default_backend())
public_key = private_key.public_key()

def encrypt(plain_text: bytes):
    """
    Encrypts plain_text using ECIES.
    Returns the cipher_text and keys (ephemeral private/public keys and shared secret).
    """
    # Generate ephemeral private key
    ephemeral_private_key = ec.generate_private_key(ec.SECP256R1(), default_backend())
    ephemeral_public_key = ephemeral_private_key.public_key()

    # Derive shared secret using ECDH
    shared_secret = ephemeral_private_key.exchange(ec.ECDH(), public_key)

    # Derive encryption key using HKDF
    encryption_key = HKDF(
        algorithm=SHA256(),
        length=32,
        salt=None,
        info=b"ecies-encryption",
        backend=default_backend()
    ).derive(shared_secret)

    # Encrypt the plain_text using AES-GCM
    iv = os.urandom(12)
    cipher = Cipher(algorithms.AES(encryption_key), modes.GCM(iv), backend=default_backend())
    encryptor = cipher.encryptor()
    cipher_text = encryptor.update(plain_text) + encryptor.finalize()

    # Return ephemeral public key (to be shared) and encrypted data
    return {
        "cipher_text": cipher_text,
        "iv": iv,
        "tag": encryptor.tag,
        "ephemeral_public_key": ephemeral_public_key.public_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PublicFormat.SubjectPublicKeyInfo
        )
    }

def decrypt(encrypted_data: dict):
    """
    Decrypts the cipher_text using ECIES.
    Requires the ephemeral public key and the private key to derive the shared secret.
    """
    cipher_text = encrypted_data["cipher_text"]
    iv = encrypted_data["iv"]
    tag = encrypted_data["tag"]
    ephemeral_public_key_bytes = encrypted_data["ephemeral_public_key"]

    # Load ephemeral public key
    ephemeral_public_key = serialization.load_pem_public_key(
        ephemeral_public_key_bytes,
        backend=default_backend()
    )

    # Derive shared secret using ECDH
    shared_secret = private_key.exchange(ec.ECDH(), ephemeral_public_key)

    # Derive decryption key using HKDF
    decryption_key = HKDF(
        algorithm=SHA256(),
        length=32,
        salt=None,
        info=b"ecies-encryption",
        backend=default_backend()
    ).derive(shared_secret)

    # Decrypt the cipher_text using AES-GCM
    cipher = Cipher(algorithms.AES(decryption_key), modes.GCM(iv, tag), backend=default_backend())
    decryptor = cipher.decryptor()
    plain_text = decryptor.update(cipher_text) + decryptor.finalize()

    return plain_text

if __name__ == "__main__":
    # Sample plain text
    plain_text = b"This is a test message for ECIES encryption."

    # Encrypt the message
    encrypted_data = encrypt(plain_text)
    print("Encrypted Data:")
    print("{")
    print(f"    'cipher_text': {encrypted_data['cipher_text']},")
    print(f"    'iv': {encrypted_data['iv']},")
    print(f"    'tag': {encrypted_data['tag']},")
    print(f"    'ephemeral_public_key': {encrypted_data['ephemeral_public_key'].decode('utf-8')}")
    print("}")

    # Decrypt the message
    decrypted_text = decrypt(encrypted_data)
    print("\nDecrypted Text:")
    print(decrypted_text.decode('utf-8'))


