import os
from flask import Flask, request
import requests

app = Flask(__name__)

CHAT_ID = str(os.environ.get("TELEGRAM_CHAT_ID"))
EMAIL_REMETENTE = os.environ.get("EMAIL_REMETENTE")
EMAIL_DESTINO = os.environ.get("EMAIL_DESTINO")
BREVO_API_KEY = os.environ.get("BREVO_API_KEY")


def enviar_email(cliente, status_horario, valor):
  url = "https://api.brevo.com/v3/smtp/email"
  headers = {
      "accept": "application/json",
      "api-key": BREVO_API_KEY,
      "content-type": "application/json",
  }

  corpo = f"""Olá,

Segue a atualização de atendimento da nossa empresa especializada em CRM, Agentes de IA e Automação:

- Cliente: {cliente}
- Horário / Status do Atendimento: {status_horario}
- Valor: R$ {valor}

Seguimos à disposição para automatizar e escalar seus processos.

Atenciosamente,
Equipe de CRM, Agentes de IA e Automação
"""

  payload = {
      "sender": {
          "name": "Equipe CRM e Automação",
          "email": EMAIL_REMETENTE,
      },
      "to": [{"email": EMAIL_DESTINO}],
      "subject": f"Relatório de Atendimento - {cliente}",
      "textContent": corpo,
  }

  resposta = requests.post(url, json=payload, headers=headers, timeout=10)
  resposta.raise_for_status()


@app.route("/", methods=["GET"])
def status():
  return "Robô ativo!", 200


@app.route("/webhook", methods=["POST"])
def webhook():
  dados = request.get_json()
  if not dados:
    return "Sem dados", 200

  mensagem = dados.get("message", {})
  if str(mensagem.get("chat", {}).get("id")) != CHAT_ID:
    return "Ignorado", 200

  texto = mensagem.get("text", "")
  partes = [p.strip() for p in texto.split(";")]

  if len(partes) >= 3:
    enviar_email(partes[0], partes[1], partes[2])

  return "OK", 200


if __name__ == "__main__":
  app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))