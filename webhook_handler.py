import config
from datetime import datetime, timedelta
from database import update_subscription_by_customer, get_user_by_asaas_customer
from asaas_service import get_subscription_info, map_asaas_status_to_internal

# Variável global para armazenar referência do bot (será definida em main.py)
bot_instance = None

def set_bot_instance(bot):
    """Define a instância do bot para notificações"""
    global bot_instance
    bot_instance = bot

def verify_asaas_webhook(payload: str, token: str) -> bool:
    """Verifica a assinatura do webhook do Asaas"""
    if not config.ASAAS_WEBHOOK_TOKEN:
        # Se não há token configurado, aceitar (não recomendado em produção)
        return True
    
    # O Asaas envia o token no header ou no payload
    # Verificar se o token corresponde
    expected_token = config.ASAAS_WEBHOOK_TOKEN
    return token == expected_token

def handle_asaas_webhook(payload: dict):
    """Processa webhook do Asaas"""
    try:
        event_type = payload.get("event")
        payment_data = payload.get("payment", {})
        subscription_data = payload.get("subscription", {})
        
        # Processar diferentes tipos de eventos
        if event_type == "PAYMENT_CONFIRMED":
            handle_payment_confirmed(payment_data)
        elif event_type == "PAYMENT_RECEIVED":
            handle_payment_received(payment_data)
        elif event_type == "PAYMENT_OVERDUE":
            handle_payment_overdue(payment_data)
        elif event_type == "PAYMENT_DELETED":
            handle_payment_deleted(payment_data)
        elif event_type == "SUBSCRIPTION_CREATED":
            handle_subscription_created(subscription_data)
        elif event_type == "SUBSCRIPTION_UPDATED":
            handle_subscription_updated(subscription_data)
        elif event_type == "SUBSCRIPTION_DELETED":
            handle_subscription_deleted(subscription_data)
        
        return {"status": "success"}
    except Exception as e:
        print(f"Erro ao processar webhook do Asaas: {e}")
        raise

def handle_payment_confirmed(payment):
    """Processa pagamento confirmado"""
    try:
        payment_id = payment.get("id")
        subscription_id = payment.get("subscription")
        customer_id = payment.get("customer")
        billing_type = payment.get("billingType", "")
        
        # Se for pagamento Pix sem assinatura, processar via payment_checker
        if billing_type == "PIX" and not subscription_id:
            from payment_checker import remove_pending_payment
            # O payment_checker já processa isso, apenas remover da lista pendente
            remove_pending_payment(payment_id)
            return
        
        if not subscription_id or not customer_id:
            return
        
        sub_info = get_subscription_info(subscription_id)
        if not sub_info:
            return
        
        # Mapear status do Asaas para interno
        status = map_asaas_status_to_internal(sub_info["status"])
        
        # Atualizar assinatura como ativa
        update_subscription_by_customer(
            asaas_customer_id=customer_id,
            asaas_subscription_id=subscription_id,
            status=status,
            current_period_end=sub_info["current_period_end"],
            grace_period_until=None  # Limpar carência
        )
        
        # Notificar usuário
        user = get_user_by_asaas_customer(customer_id)
        if user and bot_instance:
            try:
                # Montar mensagem com link do grupo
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
                
                import asyncio
                loop = asyncio.get_event_loop()
                if loop.is_running():
                    asyncio.create_task(bot_instance.send_message(chat_id=user.telegram_id, text=message))
                else:
                    loop.run_until_complete(bot_instance.send_message(chat_id=user.telegram_id, text=message))
            except Exception as e:
                print(f"Erro ao notificar usuário {user.telegram_id}: {e}")
    except Exception as e:
        print(f"Erro ao processar payment_confirmed: {e}")

def handle_payment_received(payment):
    """Processa pagamento recebido (similar ao confirmed)"""
    handle_payment_confirmed(payment)

def handle_payment_overdue(payment):
    """Processa pagamento em atraso"""
    try:
        subscription_id = payment.get("subscription")
        customer_id = payment.get("customer")
        
        if not subscription_id or not customer_id:
            return
        
        sub_info = get_subscription_info(subscription_id)
        if not sub_info:
            return
        
        # Aplicar período de carência
        grace_period_until = datetime.utcnow() + timedelta(days=config.GRACE_PERIOD_DAYS)
        
        update_subscription_by_customer(
            asaas_customer_id=customer_id,
            asaas_subscription_id=subscription_id,
            status="past_due",
            current_period_end=sub_info["current_period_end"],
            grace_period_until=grace_period_until
        )
        
        # Notificar usuário
        user = get_user_by_asaas_customer(customer_id)
        if user and bot_instance:
            try:
                message = (
                    "⚠️ Pagamento em atraso!\n\n"
                    f"Você tem {config.GRACE_PERIOD_DAYS} dias para regularizar sua assinatura.\n\n"
                    "Após esse período, você será removido do grupo.\n\n"
                    "Acesse o link de pagamento enviado anteriormente ou use /start para renovar."
                )
                bot_instance.send_message(chat_id=user.telegram_id, text=message)
            except:
                pass
    except Exception as e:
        print(f"Erro ao processar payment_overdue: {e}")

def handle_payment_deleted(payment):
    """Processa pagamento deletado (cancelamento)"""
    try:
        subscription_id = payment.get("subscription")
        customer_id = payment.get("customer")
        
        if subscription_id and customer_id:
            sub_info = get_subscription_info(subscription_id)
            if sub_info:
                grace_period_until = datetime.utcnow() + timedelta(days=config.GRACE_PERIOD_DAYS)
                
                update_subscription_by_customer(
                    asaas_customer_id=customer_id,
                    asaas_subscription_id=subscription_id,
                    status="canceled",
                    current_period_end=sub_info["current_period_end"],
                    grace_period_until=grace_period_until
                )
    except Exception as e:
        print(f"Erro ao processar payment_deleted: {e}")

def handle_subscription_created(subscription):
    """Processa criação de assinatura"""
    try:
        subscription_id = subscription.get("id")
        customer_id = subscription.get("customer")
        status = subscription.get("status", "PENDING")
        
        if subscription_id and customer_id:
            sub_info = get_subscription_info(subscription_id)
            if sub_info:
                internal_status = map_asaas_status_to_internal(status)
                update_subscription_by_customer(
                    asaas_customer_id=customer_id,
                    asaas_subscription_id=subscription_id,
                    status=internal_status,
                    current_period_end=sub_info["current_period_end"],
                    grace_period_until=None
                )
    except Exception as e:
        print(f"Erro ao processar subscription_created: {e}")

def handle_subscription_updated(subscription):
    """Processa atualização de assinatura"""
    try:
        subscription_id = subscription.get("id")
        customer_id = subscription.get("customer")
        status = subscription.get("status")
        
        if not subscription_id or not customer_id:
            return
        
        sub_info = get_subscription_info(subscription_id)
        if not sub_info:
            return
        
        # Converter data se necessário
        current_period_end = sub_info["current_period_end"]
        if isinstance(current_period_end, str):
            try:
                current_period_end = datetime.strptime(current_period_end, "%Y-%m-%d")
            except:
                current_period_end = datetime.utcnow()
        
        grace_period_until = None
        
        # Se cancelada ou inativa, aplicar carência
        internal_status = map_asaas_status_to_internal(status)
        if internal_status in ["canceled", "past_due"]:
            grace_period_until = datetime.utcnow() + timedelta(days=config.GRACE_PERIOD_DAYS)
        
        update_subscription_by_customer(
            asaas_customer_id=customer_id,
            asaas_subscription_id=subscription_id,
            status=internal_status,
            current_period_end=current_period_end,
            grace_period_until=grace_period_until
        )
        
        # Notificar se cancelada
        if internal_status == "canceled":
            user = get_user_by_asaas_customer(customer_id)
            if user and bot_instance:
                try:
                    message = (
                        "❌ Sua assinatura foi cancelada.\n\n"
                        f"Você tem {config.GRACE_PERIOD_DAYS} dias de carência.\n\n"
                        "Após esse período, você será removido do grupo."
                    )
                    bot_instance.send_message(chat_id=user.telegram_id, text=message)
                except:
                    pass
    except Exception as e:
        print(f"Erro ao processar subscription_updated: {e}")

def handle_subscription_deleted(subscription):
    """Processa exclusão de assinatura"""
    handle_subscription_updated(subscription)
