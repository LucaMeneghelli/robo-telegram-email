import urllib.request
import json

token = "8859639672:AAFFWIZ7WLNQngniebAURNXnz_kl1ChvJIE"
url = f"https://api.telegram.org/bot{token}/getUpdates"

resposta = urllib.request.urlopen(url)
dados = json.loads(resposta.read().decode())

print("RESPOSTA DO TELEGRAM:")
print(json.dumps(dados, indent=2))