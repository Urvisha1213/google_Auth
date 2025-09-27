from flask import Flask, redirect, request, session, url_for, jsonify
from requests_oauthlib import OAuth2Session
from google.oauth2 import id_token
from google.auth.transport import requests as grequests
import os

app = Flask(__name__)
app.secret_key = os.urandom(24)  # Use a secure secret key in production

# Replace with your actual credentials (no extra labels!)
GOOGLE_CLIENT_ID = 
GOOGLE_CLIENT_SECRET = 
REDIRECT_URI = "http://127.0.0.1:8000/callback"  # Must match your Flask callback route and Google Console

# OAuth endpoints
AUTHORIZATION_BASE_URL = 'https://accounts.google.com/o/oauth2/v2/auth'
TOKEN_URL = 'https://oauth2.googleapis.com/token'
SCOPE = ['https://www.googleapis.com/auth/userinfo.email',
         'https://www.googleapis.com/auth/userinfo.profile', 'openid']

@app.route('/')
def index():
    return '''
        <h2>Login</h2>
        <a href="/login"><button>Login with Google</button></a>
    '''

@app.route('/login')
def login():
    google = OAuth2Session(GOOGLE_CLIENT_ID, scope=SCOPE, redirect_uri=REDIRECT_URI)
    authorization_url, state = google.authorization_url(
        AUTHORIZATION_BASE_URL,
        access_type="offline",
        prompt="select_account"
    )
    session['oauth_state'] = state
    print("Authorization URL:", authorization_url)  
    return redirect(authorization_url)

@app.route('/callback')
def callback():
    google = OAuth2Session(GOOGLE_CLIENT_ID, state=session['oauth_state'], redirect_uri=REDIRECT_URI)
    token = google.fetch_token(
        TOKEN_URL,
        client_secret=GOOGLE_CLIENT_SECRET,
        authorization_response=request.url
    )

    # Verify the token and get user info
    idinfo = id_token.verify_oauth2_token(token['id_token'], grequests.Request(), GOOGLE_CLIENT_ID)

    session['user'] = {
        'email': idinfo['email'],
        'name': idinfo.get('name'),
        'picture': idinfo.get('picture')
    }

    return redirect(url_for('profile'))

@app.route('/profile')
def profile():
    if 'user' not in session:
        return redirect(url_for('index'))
    return jsonify(session['user'])

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('index'))

if __name__ == '__main__':
    app.run(debug=True, port=8000)
