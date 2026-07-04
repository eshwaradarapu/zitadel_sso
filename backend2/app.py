from flask import Flask, request, jsonify
import jwt
from jwt import PyJWKClient

app = Flask(__name__)

ISSUER = "https://eshwar-instance-d3tgbk.us1.zitadel.cloud"
JWKS_URL = f"{ISSUER}/oauth/v2/keys"

jwk_client = PyJWKClient(JWKS_URL)


@app.route("/sample-data")
def sample_data():

    auth_header = request.headers.get("Authorization")

    if not auth_header:
        return jsonify({
            "error": "Missing Authorization Header"
        }), 401

    if not auth_header.startswith("Bearer "):
        return jsonify({
            "error": "Invalid Authorization Header"
        }), 401

    token = auth_header.split(" ")[1]

    try:

        signing_key = (
            jwk_client.get_signing_key_from_jwt(token)
        )

        payload = jwt.decode(
            token,
            signing_key.key,
            algorithms=["RS256"],
            issuer=ISSUER,
            options={
                "verify_aud": False
            }
        )

        print("\n===== JWT VERIFIED =====")
        print(payload)
        print("========================\n")

        return jsonify({
            "message": "Token Verified",
            "caller": payload.get("client_id"),
            "data": "Hello from Backend 2"
        })

    except Exception as e:

        print("JWT ERROR:", str(e))

        return jsonify({
            "error": "Invalid Token",
            "details": str(e)
        }), 401


if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=6000,
        debug=True
    )