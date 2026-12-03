import os
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from flask import Flask, request

app = Flask(__name__)

CHAT_ID = str(os.environ.get("TELEGRAM_CHAT_ID"))
EMAIL_REMETENTE = os.environ.get("EMAIL_REMETENTE")
EMAIL_SENHA = os.environ.get("EMAIL_SENHA")
EMAIL_DESTINO = os.environ.get("EMAIL_DESTINO")


def enviar_email(cliente, status_horario, valor):
  msg = MIMEMultipart()
  msg["From"] = EMAIL_REMETENTE
  msg["To"] = EMAIL_DESTINO
  msg["Subject"] = f"Relatório de Atendimento - {cliente}"

  corpo = f"""Olá,

Segue a atualização de atendimento da nossa empresa especializada em CRM, Agentes de IA e Automação:

- Cliente: {cliente}
- Horário / Status do Atendimento: {status_horario}
- Valor: R$ {valor}

Seguimos à disposição para automatizar e escalar seus processos.

Atenciosamente,
Equipe de CRM, Agentes de IA e Automação
"""
  msg.attach(MIMEText(corpo, "plain", "utf-8"))

  # Conexão SMTP via TLS na porta 587 (compatível com o Render)
  with smtplib.SMTP("smtp.gmail.com", 587) as servidor:
    servidor.starttls()
    servidor.login(EMAIL_REMETENTE, EMAIL_SENHA)
    servidor.send_message(msg)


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