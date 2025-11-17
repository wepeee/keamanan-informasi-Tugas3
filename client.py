import requests
from des_utils import encrypt_message, decrypt_message, generate_rsa_keys, rsa_decrypt_des_key

BASE_URL = "https://groved-mark-unimpearled.ngrok-free.dev"
INIT_URL = BASE_URL + "/init_session"
SEND_URL = BASE_URL + "/send"

print("=== DES HTTP Client dengan Public-Key Key Distribution (RSA + DES) ===")
print("Pastikan server.py dan ngrok http 5000 sudah berjalan!\n")

n, e, d = generate_rsa_keys()
print(f"[INFO] Public key client (n, e)   : ({n}, {e})")
print("[INFO] Private key client (d) disimpan secara lokal.\n")

try:
    init_payload = {"n": n, "e": e}
    resp = requests.post(INIT_URL, json=init_payload, timeout=15)

    if resp.status_code != 200:
        print(f"⚠️ Gagal init sesi, status {resp.status_code}: {resp.text}")
        raise SystemExit(1)

    data_init = resp.json()
    enc_des_key = data_init.get("encrypted_des_key")
    if enc_des_key is None:
        print("⚠️ Response init tidak berisi 'encrypted_des_key'")
        raise SystemExit(1)

    SESSION_DES_KEY = rsa_decrypt_des_key(enc_des_key, d, n)
    print(f"[INFO] DES session key di client (hasil decrypt RSA): {SESSION_DES_KEY}\n")

except requests.exceptions.RequestException as e:
    print("⚠️ Error koneksi saat init sesi:", e)
    raise SystemExit(1)

while True:
    try:
        message = input("You: ").strip()
        if not message:
            continue

        cipher = encrypt_message(message, key=SESSION_DES_KEY)
        payload = {"cipher": cipher}

        resp = requests.post(SEND_URL, json=payload, timeout=15)

        if resp.status_code != 200:
            print(f"⚠️ Server error {resp.status_code}: {resp.text}")
            continue

        try:
            data = resp.json()
        except Exception as e:
            print("⚠️ Gagal parsing JSON dari server:", e)
            print("Response mentah:", resp.text)
            continue

        reply_enc = data.get("reply", "")
        if not reply_enc:
            print("⚠️ Balasan dari server kosong!")
            continue

        reply_dec = decrypt_message(reply_enc, key=SESSION_DES_KEY)

        print("\n[Encrypted reply]:", reply_enc)
        print("[Decrypted reply]:", reply_dec, "\n")

    except KeyboardInterrupt:
        print("\n❌ Program dihentikan oleh user.")
        break
    except requests.exceptions.RequestException as e:
        print("⚠️ Error koneksi:", e)
