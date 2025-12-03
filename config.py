import os
from dotenv import load_dotenv

load_dotenv()

# Telegram
TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
TELEGRAM_GROUP_ID = int(os.getenv("TELEGRAM_GROUP_ID", "0"))
TELEGRAM_GROUP_LINK = os.getenv("TELEGRAM_GROUP_LINK", "")  # Link de convite ou username do grupo

# Asaas
ASAAS_API_KEY = os.getenv("ASAAS_API_KEY")
ASAAS_WEBHOOK_TOKEN = os.getenv("ASAAS_WEBHOOK_TOKEN", "")  # Token para validar webhooks
ASAAS_SANDBOX = os.getenv("ASAAS_SANDBOX", "false").lower() == "true"
ASAAS_PRICE_MONTHLY = float(os.getenv("ASAAS_PRICE_MONTHLY", "0"))
ASAAS_PRICE_YEARLY = float(os.getenv("ASAAS_PRICE_YEARLY", "0"))

# Database
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///bot.db")

# Server
WEBHOOK_URL = os.getenv("WEBHOOK_URL", "")
WEBHOOK_PORT = int(os.getenv("WEBHOOK_PORT", os.getenv("PORT", "5000")))  # Render usa PORT
TELEGRAM_SECRET_TOKEN = os.getenv("TELEGRAM_SECRET_TOKEN", "")  # Token secreto para webhook do Telegram

# Configurações
GRACE_PERIOD_DAYS = int(os.getenv("GRACE_PERIOD_DAYS", "3"))

# Validação (apenas em runtime, não na importação)
def validate_config():
    """Valida configurações necessárias"""
    if not TELEGRAM_BOT_TOKEN:
        raise ValueError("TELEGRAM_BOT_TOKEN não configurado")
    if not ASAAS_API_KEY:
        raise ValueError("ASAAS_API_KEY não configurado")
    if not TELEGRAM_GROUP_ID:
        raise ValueError("TELEGRAM_GROUP_ID não configurado")
    if ASAAS_PRICE_MONTHLY <= 0 or ASAAS_PRICE_YEARLY <= 0:
        raise ValueError("ASAAS_PRICE_MONTHLY e ASAAS_PRICE_YEARLY devem ser maiores que zero")

