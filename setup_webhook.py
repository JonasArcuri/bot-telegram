"""
Script para configurar webhook do Telegram após deploy no Render
Execute este script após o deploy para configurar o webhook
"""
import requests
import os
from dotenv import load_dotenv

load_dotenv()

BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
WEBHOOK_URL = os.getenv("WEBHOOK_URL")
SECRET_TOKEN = os.getenv("TELEGRAM_SECRET_TOKEN", "")

if not BOT_TOKEN:
    print("❌ TELEGRAM_BOT_TOKEN não configurado")
    exit(1)

if not WEBHOOK_URL:
    print("❌ WEBHOOK_URL não configurado")
    print("💡 Configure WEBHOOK_URL no Render (ex: https://seu-bot.onrender.com)")
    exit(1)

# URL do webhook do Telegram
webhook_url = f"{WEBHOOK_URL}/webhook/telegram"

print(f"🔧 Configurando webhook do Telegram...")
print(f"📋 URL: {webhook_url}")

# Preparar dados
webhook_data = {
    "url": webhook_url,
    "allowed_updates": ["message", "callback_query", "chat_join_request"]
}

# Adicionar secret_token se configurado
if SECRET_TOKEN:
    webhook_data["secret_token"] = SECRET_TOKEN
    print(f"🔐 Secret Token: {SECRET_TOKEN[:10]}...")
else:
    print("⚠️  TELEGRAM_SECRET_TOKEN não configurado (recomendado para segurança)")

# Configurar webhook
try:
    response = requests.post(
        f"https://api.telegram.org/bot{BOT_TOKEN}/setWebhook",
        json=webhook_data,
        timeout=10
    )
    
    if response.status_code == 200:
        result = response.json()
        if result.get("ok"):
            print("✅ Webhook configurado com sucesso!")
            print(f"📋 URL: {webhook_url}")
            
            # Verificar informações do webhook
            info_response = requests.get(
                f"https://api.telegram.org/bot{BOT_TOKEN}/getWebhookInfo",
                timeout=10
            )
            if info_response.status_code == 200:
                info = info_response.json()
                if info.get("ok"):
                    webhook_info = info.get("result", {})
                    print(f"\n📊 Informações do Webhook:")
                    print(f"   URL: {webhook_info.get('url', 'N/A')}")
                    print(f"   Pendente: {webhook_info.get('pending_update_count', 0)}")
                    if webhook_info.get('last_error_date'):
                        print(f"   ⚠️  Último erro: {webhook_info.get('last_error_message', 'N/A')}")
        else:
            print(f"❌ Erro: {result.get('description', 'Erro desconhecido')}")
    else:
        print(f"❌ Erro HTTP {response.status_code}: {response.text}")
        
except requests.exceptions.RequestException as e:
    print(f"❌ Erro ao conectar com API do Telegram: {e}")
except Exception as e:
    print(f"❌ Erro inesperado: {e}")
    import traceback
    traceback.print_exc()

