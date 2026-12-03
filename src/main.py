import os
import requests
import smtplib
from email.mime.text import MIMEText
from string import Template

# --- CONFIGURAÇÕES (Vêm dos Secrets do GitHub) ---
TELEGRAM_TOKEN = os.environ["TELEGRAM_TOKEN"]
MEU_CHAT_ID = os.environ["MEU_CHAT_ID"] 
EMAIL_USER = os.environ["EMAIL_USER"]
EMAIL_PASSWORD = os.environ["EMAIL_PASSWORD"]
EMAIL_CHEFE = os.environ["EMAIL_CHEFE"]

# --- MODELO DO E-MAIL ---
TEMPLATE_EMAIL = """
Olá,

Segue o relatório de atividade em campo:

- Local / Cliente: $campo1
- Serviço Realizado: $campo2
- Status / Observações: $campo3

Atenciosamente,
"""

def enviar_email(assunto, corpo):
    msg = MIMEText(corpo, "plain", "utf-8")
    msg["Subject"] = assunto
    msg["From"] = EMAIL_USER
    msg["To"] = EMAIL_CHEFE

    with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
        server.login(EMAIL_USER, EMAIL_PASSWORD)
        server.send_message(msg)
    print("E-mail enviado com sucesso!")

def processar_telegram():
    url = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/getUpdates"
    resposta = requests.get(url).json()

    if not resposta.get("ok") or not resposta.get("result"):
        print("Nenhuma mensagem nova.")
        return

    ultimo_update_id = None

    for update in resposta["result"]:
        ultimo_update_id = update["update_id"]
        mensagem = update.get("message", {})
        chat_id = str(mensagem.get("chat", {}).get("id", ""))
        texto = mensagem.get("text", "")

        if chat_id == MEU_CHAT_ID and ";" in texto:
            partes = [p.strip() for p in texto.split(";")]
            
            if len(partes) >= 3:
                template = Template(TEMPLATE_EMAIL)
                corpo_final = template.safe_substitute(
                    campo1=partes[0],
                    campo2=partes[1],
                    campo3=partes[2]
                )
                assunto = f"Relatório de Campo - {partes[0]}"
                enviar_email(assunto, corpo_final)
            else:
                print(f"Mensagem ignorada (faltam lacunas): {texto}")

    if ultimo_update_id is not None:
        requests.get(f"{url}?offset={ultimo_update_id + 1}")

if __name__ == "__main__":
    processar_telegram()