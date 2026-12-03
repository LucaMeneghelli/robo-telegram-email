import json
import os
import smtplib
import urllib.request
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText

TOKEN = os.environ.get("TELEGRAM_TOKEN")
CHAT_ID = os.environ.get("TELEGRAM_CHAT_ID")
EMAIL_REMETENTE = os.environ.get("EMAIL_REMETENTE")
EMAIL_SENHA = os.environ.get("EMAIL_SENHA")
EMAIL_DESTINO = os.environ.get("EMAIL_DESTINO")


def buscar_ultima_mensagem():
  url = f"https://api.telegram.org/bot{TOKEN}/getUpdates"
  resposta = urllib.request.urlopen(url)
  dados = json.loads(resposta.read().decode())

  if not dados.get("result"):
    return None

  for item in reversed(dados["result"]):
    mensagem = item.get("message", {})
    if str(mensagem.get("chat", {}).get("id")) == str(CHAT_ID):
      texto = mensagem.get("text", "")
      if ";" in texto:
        return texto
  return None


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

  with smtplib.SMTP_SSL("smtp.gmail.com", 465) as servidor:
    servidor.login(EMAIL_REMETENTE, EMAIL_SENHA)
    servidor.send_message(msg)
  print("E-mail enviado com sucesso!")


def main():
  texto_telegram = buscar_ultima_mensagem()
  if not texto_telegram:
    print(
        "Nenhuma mensagem válida encontrada (use: Cliente; Horário/Status;"
        " Valor)."
    )
    return

  partes = [p.strip() for p in texto_telegram.split(";")]
  if len(partes) < 3:
    print(f"Formato inválido: '{texto_telegram}'.")
    return

  cliente, status_horario, valor = partes[0], partes[1], partes[2]
  enviar_email(cliente, status_horario, valor)


if __name__ == "__main__":
  main()