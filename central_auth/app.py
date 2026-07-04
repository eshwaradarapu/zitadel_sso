from flask import Flask, jsonify, request
import jwt

app = Flask(__name__)

# Temporary in-memory store
# Later we can replace this with Redis
revoked_sessions = set()



@app.route("/health")
def health():
    return jsonify({
        "status": "UP",
        "service": "Central Authentication Service"
    })


@app.route("/backchannel-logout", methods=["POST"])
def backchannel_logout():

    print("\n" + "=" * 60)
    print("BACKCHANNEL LOGOUT RECEIVED")
    print("=" * 60)

    logout_token = request.form.get("logout_token")

    if not logout_token:
        return jsonify({
            "error": "logout_token missing"
        }), 400

    try:

        # Decode JWT (for now without signature verification)
        decoded = jwt.decode(
            logout_token,
            options={"verify_signature": False}
        )

        print("\nDecoded Logout Token:")
        print(decoded)

        sid = decoded.get("sid")

        if sid:
            revoked_sessions.add(sid)

            print(f"\nRevoked SID Added: {sid}")

        else:
            print("\nNo SID found in logout token")

        return jsonify({
            "status": "received",
            "sid": sid
        }), 200

    except Exception as e:

        print("\nError decoding logout token:")
        print(str(e))

        return jsonify({
            "error": str(e)
        }), 500


@app.route("/validate-session", methods=["POST"])
def validate_session():

    data = request.get_json()

    if not data:
        return jsonify({
            "error": "JSON body required"
        }), 400

    sid = data.get("sid")

    if not sid:
        return jsonify({
            "error": "sid missing"
        }), 400

    if sid in revoked_sessions:

        print(f"\nRevoked SID Checked: {sid}")

        return jsonify({
            "valid": False,
            "message": "Session revoked"
        }), 200

    return jsonify({
        "valid": True
    }), 200


@app.route("/revoked-sessions")
def revoked():

    return jsonify({
        "count": len(revoked_sessions),
        "revoked_sessions": list(revoked_sessions)
    })


if __name__ == "__main__":
    app.run(debug=True, port=5001)