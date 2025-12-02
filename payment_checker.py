"""
Sistema de verificação periódica de pagamentos Pix
"""
import asyncio
from datetime import datetime
from database import get_user_by_telegram_id
from pix_service import check_payment_status, convert_pix_to_subscription, get_payment_info
import config

# Armazenar pagamentos pendentes: {payment_id: {telegram_id, plan_type, message_id}}
pending_payments = {}

def add_pending_payment(payment_id: str, telegram_id: int, plan_type: str, message_id: int = None):
    """Adiciona um pagamento à lista de verificação"""
    pending_payments[payment_id] = {
        "telegram_id": telegram_id,
        "plan_type": plan_type,
        "message_id": message_id,
        "created_at": datetime.now()
    }

def remove_pending_payment(payment_id: str):
    """Remove um pagamento da lista"""
    if payment_id in pending_payments:
        del pending_payments[payment_id]

# Variável global para armazenar referência do bot
bot_instance = None

def set_bot_instance(bot):
    """Define a instância do bot para verificação de pagamentos"""
    global bot_instance
    bot_instance = bot

async def check_pending_payments():
    """Verifica pagamentos pendentes e processa os confirmados"""
    global bot_instance
    
    if not bot_instance:
        return
    
    bot = bot_instance
    
    # Lista de pagamentos para remover (já processados)
    to_remove = []
    
    for payment_id, payment_data in pending_payments.items():
        try:
            telegram_id = payment_data["telegram_id"]
            plan_type = payment_data["plan_type"]
            
            # Verificar status do pagamento
            status = check_payment_status(payment_id)
            
            if status in ["RECEIVED", "CONFIRMED"]:
                # Pagamento confirmado!
                try:
                    # Converter em assinatura
                    subscription = convert_pix_to_subscription(
                        payment_id=payment_id,
                        telegram_id=telegram_id,
                        plan_type=plan_type
                    )
                    
                    if subscription:
                        # Notificar usuário
                        if config.TELEGRAM_GROUP_LINK:
                            group_link = config.TELEGRAM_GROUP_LINK
                        else:
                            group_link = f"https://t.me/c/{str(config.TELEGRAM_GROUP_ID)[4:]}" if str(config.TELEGRAM_GROUP_ID).startswith("-100") else f"https://t.me/{config.TELEGRAM_GROUP_ID}"
                        
                        message = (
                            "✅ Pagamento confirmado!\n\n"
                            "Sua assinatura está ativa!\n\n"
                            f"Clique no link abaixo para acessar o grupo privado:\n\n"
                            f"{group_link}"
                        )
                        
                        await bot.send_message(
                            chat_id=telegram_id,
                            text=message
                        )
                        
                        # Marcar para remover
                        to_remove.append(payment_id)
                        
                except Exception as e:
                    print(f"Erro ao processar pagamento confirmado {payment_id}: {e}")
            
            elif status == "OVERDUE":
                # Pagamento vencido - remover da lista
                to_remove.append(payment_id)
                
        except Exception as e:
            print(f"Erro ao verificar pagamento {payment_id}: {e}")
    
    # Remover pagamentos processados
    for payment_id in to_remove:
        remove_pending_payment(payment_id)

def setup_payment_checker(scheduler):
    """Configura verificação periódica de pagamentos"""
    # Verificar a cada 30 segundos
    scheduler.add_job(
        check_pending_payments,
        trigger="interval",
        seconds=30,
        id="check_pending_payments",
        replace_existing=True
    )
    print("Verificador de pagamentos Pix configurado (a cada 30 segundos)")

