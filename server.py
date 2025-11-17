from flask import Flask, request, jsonify
from des_utils import encrypt_message, decrypt_message, generate_des_key, rsa_encrypt_des_key

app = Flask(__name__)

# Global untuk menyimpan public key client dan session key DES
CLIENT_N = None
CLIENT_E = None
SESSION_DES_KEY = None

@app.route("/init_session", methods=["POST"])
def init_session():
    """
    Tahap inisialisasi:
    - Client mengirim public key RSA (n, e)
    - Server membuat random DES key (8 digit)
    - Server mengenkripsi DES key dengan RSA (public key client)
    - Server kirim balik DES key terenkripsi tersebut
    """
    global CLIENT_N, CLIENT_E, SESSION_DES_KEY

    data = request.get_json(force=True)
    print("\n[DEBUG] Init data diterima:", data)

    try:
        CLIENT_N = int(data.get("n"))
        CLIENT_E = int(data.get("e"))
    except (TypeError, ValueError):
        return jsonify({"error": "Format n/e tidak valid"}), 400

    # Generate kunci DES acak untuk sesi ini
    SESSION_DES_KEY = generate_des_key()
    print(f"[INFO] DES session key (server side): {SESSION_DES_KEY}")

    # Enkripsi kunci DES dengan public key client
    enc_key = rsa_encrypt_des_key(SESSION_DES_KEY, CLIENT_E, CLIENT_N)

    # Kirim ciphertext (integer) ke client
    return jsonify({"encrypted_des_key": enc_key})

@app.route("/send", methods=["POST"])
def receive_message():
    """
    Endpoint utama untuk menerima pesan terenkripsi DES dari client.
    Di sini server:
    - Mendekripsi cipher dengan SESSION_DES_KEY
    - Menampilkan plaintext di server
    - Meminta input balasan, lalu mengenkripsi dengan SESSION_DES_KEY
    - Mengirim balik cipher balasan ke client
    """
    global SESSION_DES_KEY

    if SESSION_DES_KEY is None:
        return jsonify({"error": "Session key belum diinisialisasi. Panggil /init_session dulu."}), 400

    data = request.get_json(force=True)   # force JSON parse
    print("\n[DEBUG] Data /send diterima:", data)

    encrypted_text = data.get("cipher", "")
    if not encrypted_text:
        return jsonify({"error": "Field 'cipher' kosong"}), 400

    # Dekripsi pesan dari client dengan DES session key
    decrypted = decrypt_message(encrypted_text, key=SESSION_DES_KEY)
    print("[Decrypted dari client]:", decrypted)

    # Ambil balasan dari user server, lalu enkripsi juga dengan DES session key
    reply_text = input("Balas pesan: ")
    reply_encrypted = encrypt_message(reply_text, key=SESSION_DES_KEY)
    return jsonify({"reply": reply_encrypted})

if __name__ == "__main__":
    app.run(port=5000)
