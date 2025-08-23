import base64
from cryptography.fernet import Fernet

def generate_key() -> bytes:
    """Gera uma chave de criptografia Fernet."""
    return Fernet.generate_key()


def criptografar(msg: str, key: bytes) -> bytes:
    """Criptografa uma mensagem usando a chave Fernet fornecida."""
    fernet = Fernet(key)
    criptografada = fernet.encrypt(msg.encode())
    return criptografada


def descriptografar(msg_criptografada: bytes, key: bytes) -> str:
    """Descriptografa uma mensagem usando a chave Fernet fornecida."""
    fernet = Fernet(key)
    decrypted_message = fernet.decrypt(msg_criptografada).decode()
    return decrypted_message


def encode_to_string(msg: bytes) -> str:
    """Converte uma mensagem em bytes em uma string segura usando Base64."""
    return base64.urlsafe_b64encode(msg).decode("utf-8")


def decode_to_bytes(msg: str) -> bytes:
    """Decodifica uma string codificada em Base64 segura de volta para bytes."""
    return base64.urlsafe_b64decode(msg)
