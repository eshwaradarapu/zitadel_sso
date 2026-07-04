


from urllib import response

from flask import Flask, request, jsonify, g
from flask_cors import CORS
from functools import wraps
import requests

app = Flask(__name__)

CORS(
    app,
    resources={
        r"/*": {
            "origins": "http://localhost:3000"
        }
    }
)

CLIENT_ID = "376495012201964967"
CLIENT_SECRET = "OzToG1avh6svULa7wV4LppF2M0esam6uHFtlbgjX2JzL1i0kwYAjnoiABFTkHHlf"

CLIENT_ID2="377539870287107682"
CLIENT_SECRET2="hK8hzvtM4pGujeo5bcxuBYXRjlTmhfW1FtvHadUOvBtWshq8MZ6NNoz2p3O5nPjd"
SERVICE_USER_CLIENT_ID="ats-service"
SERVICE_USER_CLIENT_SECRET="1hucPX5BSfRWBKhcIhfygtpNnDB5o0Fvg8fxi0b5ofWwqrTSPzikTi2YQXytOtY6"
INTROSPECTION_ENDPOINT = (
    "https://eshwar-instance-d3tgbk.us1.zitadel.cloud/oauth/v2/introspect"
)
TOKEN_ENDPOINT = (
    "https://eshwar-instance-d3tgbk.us1.zitadel.cloud/oauth/v2/token"
)

#implementing sso  by sending the introspection request for session detection and validation 
def introspect_token(token):

    try:

        response = requests.post(
            INTROSPECTION_ENDPOINT,
            data={
                "token": token
            },
            auth=(
                CLIENT_ID,
                CLIENT_SECRET
            ),
            timeout=10
        )

        result = response.json()

        print("\n========== INTROSPECTION ==========")
        print(result)
        print("===================================\n")

        return result

    except Exception as e:

        print("INTROSPECTION ERROR:", str(e))

        return {
            "active": False,
            "error": str(e)
        }


def require_auth(f):

    @wraps(f)
    def decorated(*args, **kwargs):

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

        result = introspect_token(token)

        if not result.get("active"):
            return jsonify({
                "error": "Session Expired",
                "active": False
            }), 401

        g.user = {
            "id": result.get("sub"),
            "email": result.get("email"),
            "name": result.get("name"),
            "username": result.get("username")
        }

        return f(*args, **kwargs)

    return decorated

@app.route("/validate-session-test")
def validate_session_test():

    sid = request.headers.get("X-Session-ID")

    if not sid:
        return jsonify({
            "error": "SID missing"
        }), 400

    response = requests.post(
        "http://localhost:5001/validate-session",
        json={
            "sid": sid
        }
    )

    return jsonify(response.json())

@app.route("/")
def home():

    return jsonify({
        "message": "Flask Backend Running"
    })


@app.route("/profile")
@require_auth
def profile():

    return jsonify({
        "active": True,
        "user": g.user
    })


@app.route("/jobs")
@require_auth
def jobs():

    return jsonify({
        "message": f"Jobs visible to {g.user['email']}"
    })


@app.route("/resume")
@require_auth
def resume():

    return jsonify({
        "message": f"Resume data for {g.user['email']}"
    })

#this is for getting access token for the backend to backend authentication
@app.route("/call-backend-2")
def call_backend_2():

    try:

        # Get service token
        token_response = requests.post(
            TOKEN_ENDPOINT,
            data={
                "grant_type": "client_credentials",
                "scope": (
                    "openid profile "
                    "urn:zitadel:iam:org:project:id:zitadel:aud"
                )
            },
            auth=(
                SERVICE_USER_CLIENT_ID,
                SERVICE_USER_CLIENT_SECRET
            ),
            timeout=10
        )

        token_data = token_response.json()

        access_token = token_data["access_token"]

        print("\n========== SERVICE TOKEN ==========")
        print(access_token)
        print("===================================\n")

        # Call Backend 2
        response = requests.get(
            "http://localhost:6000/sample-data",
            headers={
                "Authorization": f"Bearer {access_token}"
            },
            timeout=10
        )

        print("\n========== BACKEND 2 RESPONSE ==========")
        print(response.text)
        print("========================================\n")

        return jsonify(response.json())

    except Exception as e:

        return jsonify({
            "error": str(e)
        }), 500



#implementing token exchange for backend to backend communication (this includes the user context also in the token , this is the difference between this and earlier route which implements using service user client id  )
@app.route("/call-backend-2-token-exchange")
def call_backend_2_token_exchange():

    try:

        auth_header = request.headers.get("Authorization")

        if not auth_header:
            return jsonify({
                "error": "Missing Authorization Header"
            }), 401

        user_token = auth_header.split(" ")[1]

        exchange_response = requests.post(
            TOKEN_ENDPOINT,
            data={
                "grant_type":
                "urn:ietf:params:oauth:grant-type:token-exchange",

                "subject_token":
                user_token,

                "subject_token_type":
                "urn:ietf:params:oauth:token-type:access_token",

                "requested_token_type":
                "urn:ietf:params:oauth:token-type:jwt"

                # later:
                # "audience": "resume-service"
            },
            auth=(
                CLIENT_ID2,
                CLIENT_SECRET2
            ),
            timeout=10
        )

        print("\n========== TOKEN EXCHANGE ==========")
        print("STATUS:", exchange_response.status_code)
        print("TEXT:", exchange_response.text)
        print("====================================\n")
        if exchange_response.status_code != 200:
            return jsonify({
                "error": "Token exchange failed",
                "details": exchange_response.text
            }), 400

        exchanged_token = (
            exchange_response.json()["access_token"]
        )

        response = requests.get(
            "http://localhost:6000/sample-data",
            headers={
                "Authorization":
                f"Bearer {exchanged_token}"
            },
            timeout=10
        )

        return jsonify(response.json())

    except Exception as e:

        return jsonify({
            "error": str(e)
        }), 500






if __name__ == "__main__":

    app.run(
        host="0.0.0.0",
        port=5000,
        debug=True,
        use_reloader=False
    )

