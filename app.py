from flask import Flask
from flask import render_template
from flask import redirect
from flask import request
from flask import session
from flask import url_for

from requests_oauthlib import OAuth2Session

import os

###########################################################

CLIENT_ID='Seu Client ID'
CLIENT_SECRET='Seu Client Secret'
REDIRECT_URI='http://localhost:5000/callback'

AUTH_URL = "https://suap.ifrn.edu.br/o/authorize/"
TOKEN_URL = "https://suap.ifrn.edu.br/o/token/"
API_BASE_URL = "https://suap.ifrn.edu.br"

# Permite utilizar o OAuth sem HTTPS
os.environ['OAUTHLIB_INSECURE_TRANSPORT'] = '1'

###########################################################

app = Flask(__name__)
app.secret_key = os.urandom(24)  # Para gerenciar a sessão


### Rota padrão #############
@app.route("/")
def index():
    return render_template("index.html")



### Rota de login #############
@app.route("/login")
def login():
    suap = OAuth2Session(CLIENT_ID, redirect_uri=REDIRECT_URI)
    authorization_url, state = suap.authorization_url(AUTH_URL)

    session['oauth_state'] = state          # Salva o state na sessão para verificação posterior
    return redirect(authorization_url)



### Rota de callback após o login #############
@app.route("/callback")
def callback():
    suap = OAuth2Session(CLIENT_ID, redirect_uri=REDIRECT_URI, state=session.get("oauth_state"))

    token = suap.fetch_token(
        TOKEN_URL,
        authorization_response=request.url,
        client_secret=CLIENT_SECRET
    )

    session['suap_token'] = token           # Armazena o token na sessão
    
    session.pop('oauth_state', None)        # Remove o state da sessão

    return redirect(url_for("perfil"))



### Rota que exibe informações do usuário logado #############
@app.route("/perfil")
def perfil():
    suap = OAuth2Session(CLIENT_ID, token=session['suap_token'])

    perfil = suap.get(API_BASE_URL + "/api/rh/eu/").json()

    return render_template('perfil.html', perfil=perfil)



### Rota de logout #############
@app.route("/logout")
def logout():
    session.pop('suap_token', None)
    return redirect("https://suap.ifrn.edu.br/comum/logout/")