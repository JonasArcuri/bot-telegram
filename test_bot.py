"""
Script simples para testar se o bot está funcionando
"""
import asyncio
from telegram import Bot
import os
from dotenv import load_dotenv

load_dotenv()

async def test_bot():
    """Testa conexão com o bot"""
    token = os.getenv('TELEGRAM_BOT_TOKEN')
    
    if not token:
        print("❌ Erro: TELEGRAM_BOT_TOKEN não encontrado no .env")
        return
    
    try:
        bot = Bot(token=token)
        info = await bot.get_me()
        
        print("✅ Bot conectado com sucesso!")
        print(f"   Nome: {info.first_name}")
        print(f"   Username: @{info.username}")
        print(f"   ID: {info.id}")
        print("\n💡 Agora você pode testar enviando /start no Telegram!")
        
    except Exception as e:
        print(f"❌ Erro ao conectar: {e}")
        print("\nVerifique:")
        print("1. Se o token está correto no arquivo .env")
        print("2. Se o arquivo .env existe")
        print("3. Se há conexão com a internet")

if __name__ == "__main__":
    asyncio.run(test_bot())

