import requests
import config
from datetime import datetime
from typing import Optional, Dict

# Base URL da API do Asaas
def get_api_url():
    """Retorna a URL base da API do Asaas"""
    if config.ASAAS_SANDBOX:
        return "https://sandbox.asaas.com/api/v3"
    return "https://www.asaas.com/api/v3"

def get_headers():
    """Retorna headers para requisições à API do Asaas"""
    # A API do Asaas usa access_token como header
    return {
        "access_token": config.ASAAS_API_KEY,
        "Content-Type": "application/json"
    }

def get_auth_params():
    """Retorna parâmetros de autenticação para query string (alternativa)"""
    return {
        "access_token": config.ASAAS_API_KEY
    }

def create_customer(telegram_id: int, name: str = None, email: str = None, cpf_cnpj: str = None):
    """Cria ou busca cliente no Asaas"""
    try:
        from database import get_user_by_telegram_id, create_or_update_user
        
        user = get_user_by_telegram_id(telegram_id)
        customer_id = None
        
        # Se usuário já existe e tem customer_id, verificar se ainda existe no Asaas
        if user and user.asaas_customer_id:
            response = requests.get(
                f"{get_api_url()}/customers/{user.asaas_customer_id}",
                headers=get_headers()
            )
            if response.status_code == 200:
                customer = response.json()
                # Se CPF mudou, atualizar no Asaas
                if cpf_cnpj and customer.get("cpfCnpj") != cpf_cnpj:
                    # Atualizar cliente no Asaas
                    update_data = {"cpfCnpj": cpf_cnpj}
                    if name:
                        update_data["name"] = name
                    requests.put(
                        f"{get_api_url()}/customers/{user.asaas_customer_id}",
                        headers=get_headers(),
                        json=update_data
                    )
                return user.asaas_customer_id
        
        # Usar dados do usuário se disponíveis
        if user:
            if not name and user.name:
                name = user.name
            if not cpf_cnpj and user.cpf_cnpj:
                cpf_cnpj = user.cpf_cnpj
        
        # Criar novo cliente
        customer_data = {
            "name": name or f"Usuário Telegram {telegram_id}",
            "externalReference": str(telegram_id),  # Referência externa com Telegram ID
        }
        
        if email:
            customer_data["email"] = email
        if cpf_cnpj:
            customer_data["cpfCnpj"] = cpf_cnpj
        
        response = requests.post(
            f"{get_api_url()}/customers",
            headers=get_headers(),
            json=customer_data
        )
        
        if response.status_code in [200, 201]:
            customer = response.json()
            customer_id = customer.get("id")
            # Salvar no banco
            create_or_update_user(
                telegram_id=telegram_id,
                asaas_customer_id=customer_id,
                cpf_cnpj=cpf_cnpj,
                name=name,
                email=email
            )
            return customer_id
        else:
            print(f"Erro ao criar cliente no Asaas: {response.status_code} - {response.text}")
            raise Exception(f"Erro ao criar cliente: {response.text}")
    except Exception as e:
        print(f"Erro ao criar/buscar customer: {e}")
        raise

def create_subscription(telegram_id: int, plan_type: str) -> Dict:
    """Cria assinatura recorrente no Asaas
    
    Args:
        telegram_id: ID do Telegram do usuário
        plan_type: 'monthly' ou 'yearly'
    
    Returns:
        Dict com informações da assinatura e link de pagamento
    """
    try:
        from database import get_user_by_telegram_id
        
        # Buscar ou criar cliente
        customer_id = create_customer(telegram_id)
        
        # Determinar preço e ciclo
        if plan_type == "monthly":
            value = config.ASAAS_PRICE_MONTHLY
            cycle = "MONTHLY"
        elif plan_type == "yearly":
            value = config.ASAAS_PRICE_YEARLY
            cycle = "YEARLY"
        else:
            raise ValueError("plan_type deve ser 'monthly' ou 'yearly'")
        
        # Criar assinatura
        subscription_data = {
            "customer": customer_id,
            "billingType": "CREDIT_CARD",  # Aceita cartão e Pix
            "value": value,
            "nextDueDate": None,  # Asaas calcula automaticamente
            "cycle": cycle,
            "description": f"Assinatura {plan_type} - Telegram Bot",
            "externalReference": f"telegram_{telegram_id}",
        }
        
        response = requests.post(
            f"{get_api_url()}/subscriptions",
            headers=get_headers(),
            json=subscription_data
        )
        
        if response.status_code in [200, 201]:
            subscription = response.json()
            
            # Criar link de pagamento (checkout)
            payment_link = create_payment_link(subscription.get("id"), customer_id, value)
            
            return {
                "subscription_id": subscription.get("id"),
                "customer_id": customer_id,
                "status": subscription.get("status", "PENDING"),
                "payment_link": payment_link,
            }
        else:
            print(f"Erro ao criar assinatura: {response.status_code} - {response.text}")
            raise Exception(f"Erro ao criar assinatura: {response.text}")
    except Exception as e:
        print(f"Erro ao criar subscription: {e}")
        raise

def create_payment_link(subscription_id: str, customer_id: str, value: float) -> str:
    """Cria link de pagamento para a assinatura"""
    try:
        # O Asaas retorna invoiceUrl na resposta da assinatura
        # Vamos buscar a assinatura para obter o link
        sub_info = get_subscription_info(subscription_id)
        if sub_info:
            # Tentar criar uma cobrança vinculada à assinatura
            from datetime import datetime, timedelta
            due_date = (datetime.now() + timedelta(days=3)).strftime("%Y-%m-%d")
            
            payment_data = {
                "customer": customer_id,
                "billingType": "CREDIT_CARD",  # Aceita cartão e Pix
                "value": value,
                "dueDate": due_date,
                "subscription": subscription_id,
                "externalReference": f"sub_{subscription_id}",
            }
            
            response = requests.post(
                f"{get_api_url()}/payments",
                headers=get_headers(),
                json=payment_data
            )
            
            if response.status_code in [200, 201]:
                payment = response.json()
                invoice_url = payment.get("invoiceUrl")
                if invoice_url:
                    return invoice_url
        
        # Fallback: URL do checkout do Asaas (precisa ser configurado no painel)
        base_url = "https://sandbox.asaas.com" if config.ASAAS_SANDBOX else "https://www.asaas.com"
        return f"{base_url}/c/{customer_id}"
    except Exception as e:
        print(f"Erro ao criar payment link: {e}")
        # Fallback
        base_url = "https://sandbox.asaas.com" if config.ASAAS_SANDBOX else "https://www.asaas.com"
        return f"{base_url}/c/{customer_id}"

def get_subscription_info(subscription_id: str) -> Optional[Dict]:
    """Busca informações da assinatura no Asaas"""
    try:
        response = requests.get(
            f"{get_api_url()}/subscriptions/{subscription_id}",
            headers=get_headers()
        )
        
        if response.status_code == 200:
            sub = response.json()
            # Converter data do Asaas para datetime
            next_due_date = None
            if sub.get("nextDueDate"):
                try:
                    next_due_date = datetime.strptime(sub.get("nextDueDate"), "%Y-%m-%d")
                except:
                    pass
            
            return {
                "id": sub.get("id"),
                "status": sub.get("status"),  # ACTIVE, INACTIVE, EXPIRED, etc
                "customer_id": sub.get("customer"),
                "current_period_end": next_due_date,
                "value": sub.get("value"),
            }
        return None
    except Exception as e:
        print(f"Erro ao buscar subscription: {e}")
        return None

def get_customer_subscription(customer_id: str) -> Optional[Dict]:
    """Busca assinatura ativa do customer"""
    try:
        response = requests.get(
            f"{get_api_url()}/subscriptions",
            headers=get_headers(),
            params={"customer": customer_id, "status": "ACTIVE"}
        )
        
        if response.status_code == 200:
            data = response.json()
            if data.get("data") and len(data["data"]) > 0:
                sub = data["data"][0]
                next_due_date = None
                if sub.get("nextDueDate"):
                    try:
                        next_due_date = datetime.strptime(sub.get("nextDueDate"), "%Y-%m-%d")
                    except:
                        pass
                
                return {
                    "id": sub.get("id"),
                    "status": sub.get("status"),
                    "current_period_end": next_due_date,
                }
        return None
    except Exception as e:
        print(f"Erro ao buscar subscription do customer: {e}")
        return None

def map_asaas_status_to_internal(asaas_status: str) -> str:
    """Mapeia status do Asaas para status interno"""
    status_map = {
        "ACTIVE": "active",
        "INACTIVE": "canceled",
        "EXPIRED": "canceled",
        "OVERDUE": "past_due",
        "PENDING": "pending",
    }
    return status_map.get(asaas_status.upper(), "unknown")

