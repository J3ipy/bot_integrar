# enviar.py
import os
import requests
from dotenv import load_dotenv

# Carrega as variáveis de ambiente do arquivo .env
load_dotenv()

# Pega as credenciais do ambiente
whatsapp_token = os.getenv("WHATSAPP_TOKEN")
phone_id = os.getenv("PHONE_ID")

# Verifica se as variáveis foram carregadas
if not whatsapp_token or not phone_id:
    print("Erro: WHATSAPP_TOKEN ou PHONE_ID não encontrados no arquivo .env")
else:
    # Número de telefone para o qual você quer enviar a mensagem (com código do país e DDD)
    # IMPORTANTE: Para testes, este número precisa ser o mesmo que você verificou no painel da Meta.
    numero_destino = "5511999998888" # Substitua pelo número de destino

    # Monta a URL da API
    url = f"https://graph.facebook.com/v20.0/{phone_id}/messages"

    # Monta os cabeçalhos da requisição
    headers = {
        "Authorization": f"Bearer {whatsapp_token}",
        "Content-Type": "application/json",
    }

    # Monta o corpo (payload) da mensagem
    data = {
        "messaging_product": "whatsapp",
        "to": numero_destino,
        "type": "text",
        "text": {
            "preview_url": False,
            "body": "Olá! Esta é uma mensagem de teste enviada via API do WhatsApp Cloud. 🚀"
        }
    }

    # Faz a requisição POST
    response = requests.post(url, headers=headers, json=data)

    # Imprime a resposta da API
    print(f"Status Code: {response.status_code}")
    print(f"Response JSON: {response.json()}")