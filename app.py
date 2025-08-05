# app.py
import os
import json
import requests
from flask import Flask, request, jsonify
from dotenv import load_dotenv

# Inicia o Flask e carrega o .env
app = Flask(__name__)
load_dotenv()

# Pega as credenciais do ambiente
WHATSAPP_TOKEN = os.getenv("WHATSAPP_TOKEN")
PHONE_ID = os.getenv("PHONE_ID")
VERIFY_TOKEN = os.getenv("VERIFY_TOKEN") # O token de verificação que você criou

# Função para enviar a mensagem de resposta
def enviar_mensagem_whatsapp(id_destino, mensagem):
    """Envia uma mensagem de texto simples para o destinatário."""
    url = f"https://graph.facebook.com/v20.0/{PHONE_ID}/messages"
    headers = {
        "Authorization": f"Bearer {WHATSAPP_TOKEN}",
        "Content-Type": "application/json",
    }
    data = {
        "messaging_product": "whatsapp",
        "to": id_destino,
        "type": "text",
        "text": {"body": mensagem},
    }
    try:
        response = requests.post(url, headers=headers, json=data)
        response.raise_for_status()  # Lança um erro para status codes ruins (4xx ou 5xx)
        print(f"Mensagem enviada para {id_destino}: {response.status_code}")
        return response.json()
    except requests.exceptions.RequestException as e:
        print(f"Erro ao enviar mensagem: {e}")
        return None

# Endpoint do Webhook
@app.route("/webhook", methods=["GET", "POST"])
def webhook():
    # Desafio de verificação do Webhook (GET)
    if request.method == "GET":
        mode = request.args.get("hub.mode")
        token = request.args.get("hub.verify_token")
        challenge = request.args.get("hub.challenge")

        if mode == "subscribe" and token == VERIFY_TOKEN:
            print("WEBHOOK_VERIFIED")
            return challenge, 200
        else:
            print("VERIFICATION_FAILED")
            return "Verification failed", 403

    # Recebendo notificações de mensagens (POST)
    if request.method == "POST":
        data = request.get_json()
        print(json.dumps(data, indent=2)) # Imprime o payload completo para depuração

        if data and "entry" in data:
            for entry in data["entry"]:
                if "changes" in entry:
                    for change in entry["changes"]:
                        if (change.get("field") == "messages" and
                            change.get("value") and
                            "messages" in change["value"]):

                            # Extrai os detalhes da mensagem
                            mensagem_info = change["value"]["messages"][0]
                            numero_remetente = mensagem_info["from"]
                            texto_recebido = mensagem_info["text"]["body"]

                            # Lógica simples de resposta automática
                            resposta = f"Olá! Você disse: '{texto_recebido}'. Este é um bot automático."

                            # Envia a resposta
                            enviar_mensagem_whatsapp(numero_remetente, resposta)

        return "OK", 200

    # Se não for GET nem POST
    return "Método não permitido", 405

# Rota raiz para teste
@app.route("/")
def index():
    return "<h1>Servidor do Bot de WhatsApp está no ar!</h1>"

# Inicia o servidor
if __name__ == "__main__":
    # O Flask roda na porta 5000 por padrão.
    # Para deploy, a plataforma geralmente escolhe a porta.
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=True)