from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.primitives import hashes
from cryptography.exceptions import InvalidTag
from cryptography.hazmat.backends import default_backend
import base64
import os
import json
from datetime import date
KEY_FILE_PATH = "c:\Program Files\Odoo 17.0.20250301\server\odoo\coustem_modules\hospital\security\master.key"

def load_master_key():
    """تحميل المفتاح الأساسي من ملف"""
    if not os.path.exists(KEY_FILE_PATH):
        raise FileNotFoundError(f"ملف المفتاح غير موجود: {KEY_FILE_PATH}")
    
    with open(KEY_FILE_PATH, "rb") as f:
        master_key = f.read(32)
    
    if len(master_key) != 32:
        raise ValueError("المفتاح الرئيسي يجب أن يكون 32 بايت بالضبط")
    
    return master_key


def generate_record_key(salt: bytes) -> bytes:
    """توليد مفتاح مشتق باستخدام PBKDF2"""
    kdf = PBKDF2HMAC(
        algorithm=hashes.SHA256(),
        length=32,
        salt=salt,
        iterations=200000,
        backend=default_backend()
    )
    master_key = load_master_key()
    record_key = kdf.derive(master_key)
    return record_key


def encrypt_data(plaintext: str) -> str:
    """تشفير البيانات مع إنشاء nonce و salt و tag"""
    salt = os.urandom(16)
    nonce = os.urandom(12)
    key = generate_record_key(salt)

    aesgcm = AESGCM(key)
    data = plaintext.encode('utf-8')
    encrypted_data = aesgcm.encrypt(nonce, data, None)
    ciphertext, tag = encrypted_data[:-16], encrypted_data[-16:]


    return json.dumps({
        "salt": base64.b64encode(salt).decode(),
        "nonce": base64.b64encode(nonce).decode(),
        "ciphertext": base64.b64encode(ciphertext).decode(),
        "tag": base64.b64encode(tag).decode(),
    })


def decrypt_data(encrypted_packet_str: str) -> str:
    """فك تشفير البيانات مع التحقق من التكامل"""
    try:
        packet = json.loads(encrypted_packet_str)
        salt = base64.b64decode(packet["salt"])
        nonce = base64.b64decode(packet["nonce"])
        ciphertext = base64.b64decode(packet["ciphertext"])
        tag = base64.b64decode(packet["tag"])

        key = generate_record_key(salt)
        aesgcm = AESGCM(key)
        encrypted_data = ciphertext + tag

        decrypted_data = aesgcm.decrypt(nonce, encrypted_data, None)
        return decrypted_data.decode('utf-8')

    except InvalidTag:
        return" البيانات قد تم تعديلها أو تالفّة ولا يمكن الوثوق بها."

    except KeyError as e:
        return" الحزمة المشفرة تحتوي على بيانات ناقصة."

    except json.JSONDecodeError:
        return" تنسيق البيانات غير صحيح (JSON)"

    except Exception as e:
        return f" حدث خطأ غير متوقع أثناء فك التشفير: {e}"