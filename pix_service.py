"""
Serviço para gerenciar pagamentos Pix via Asaas
"""
import requests
import config
from datetime import datetime, timedelta
from typing import Optional, Dict
import qrcode
from io import BytesIO
from PIL import Image

def get_api_url():
    """Retorna a URL base da API do Asaas"""
    if config.ASAAS_SANDBOX:
        return "https://sandbox.asaas.com/api/v3"
    return "https://www.asaas.com/api/v3"

def get_headers():
    """Retorna headers para requisições à API do Asaas"""
    return {
        "access_token": config.ASAAS_API_KEY,
        "Content-Type": "application/json"
    }

def create_pix_payment(telegram_id: int, plan_type: str, cpf_cnpj: str = None, name: str = None) -> Dict:
    """Cria uma cobrança Pix no Asaas
    
    Args:
        telegram_id: ID do Telegram do usuário
        plan_type: 'monthly' ou 'yearly'
        cpf_cnpj: CPF ou CNPJ do usuário (obrigatório para Pix)
        name: Nome do usuário
    
    Returns:
        Dict com informações do pagamento Pix incluindo código e QR Code
    """
    try:
        from asaas_service import create_customer
        import asaas_service
        
        # Validar CPF/CNPJ (obrigatório para Pix)
        if not cpf_cnpj:
            raise ValueError("CPF/CNPJ é obrigatório para pagamentos Pix")
        
        # Buscar ou criar cliente (com CPF/CNPJ)
        customer_id = asaas_service.create_customer(
            telegram_id=telegram_id,
            cpf_cnpj=cpf_cnpj,
            name=name
        )
        
        if not customer_id:
            raise Exception("Não foi possível criar ou buscar o cliente no Asaas")
        
        # Determinar preço
        if plan_type == "monthly":
            value = config.ASAAS_PRICE_MONTHLY
            description = "Assinatura Mensal - Telegram Bot"
        elif plan_type == "yearly":
            value = config.ASAAS_PRICE_YEARLY
            description = "Assinatura Anual - Telegram Bot"
        else:
            raise ValueError("plan_type deve ser 'monthly' ou 'yearly'")
        
        # Data de vencimento (3 dias)
        due_date = (datetime.now() + timedelta(days=3)).strftime("%Y-%m-%d")
        
        # Criar cobrança Pix
        payment_data = {
            "customer": customer_id,
            "billingType": "PIX",  # Tipo Pix
            "value": value,
            "dueDate": due_date,
            "description": description,
            "externalReference": f"telegram_{telegram_id}_{plan_type}_{int(datetime.now().timestamp())}",
        }
        
        print(f"Criando pagamento Pix com dados: {payment_data}")
        
        response = requests.post(
            f"{get_api_url()}/payments",
            headers=get_headers(),
            json=payment_data
        )
        
        if response.status_code in [200, 201]:
            payment = response.json()
            payment_id = payment.get("id")
            
            if not payment_id:
                raise Exception(f"Pagamento criado mas ID não retornado. Resposta: {payment}")
            
            # Log para debug
            print(f"Pagamento Pix criado com sucesso. ID: {payment_id}")
            
            # Segundo a documentação do Asaas, o código Pix NÃO vem na resposta inicial
            # É necessário fazer uma requisição separada ao endpoint /pixQrCode
            import time
            time.sleep(1)  # Aguardar 1 segundo para o Asaas processar
            
            # Buscar o código Pix via endpoint específico
            print(f"Buscando código Pix para o pagamento {payment_id}...")
            pix_copia_cola = get_pix_qr_code(payment_id)
            
            # Se não conseguiu, tentar novamente após mais um delay
            if not pix_copia_cola:
                print("Código Pix não encontrado na primeira tentativa. Aguardando e tentando novamente...")
                time.sleep(2)
                pix_copia_cola = get_pix_qr_code(payment_id)
            
            # Se ainda não conseguiu, tentar buscar nas informações do pagamento
            if not pix_copia_cola:
                print("Tentando buscar código Pix nas informações do pagamento...")
                payment_info = get_payment_info(payment_id)
                if payment_info:
                    pix_copia_cola = payment_info.get("pixCopiaECola") or payment_info.get("pixCopiaCola")
            
            # Se ainda não tiver código, verificar se há erro na resposta
            if not pix_copia_cola:
                error_message = payment.get("errors") or payment.get("error") or "Código Pix não disponível"
                print(f"Erro: Código Pix não encontrado após múltiplas tentativas.")
                print(f"Payment ID: {payment_id}")
                print(f"Resposta do pagamento: {payment}")
                raise Exception(f"Não foi possível obter o código Pix. Verifique se sua conta Asaas tem chave Pix cadastrada e se o pagamento foi criado corretamente. {error_message}")
            
            print(f"Código Pix obtido com sucesso!")
            
            return {
                "payment_id": payment_id,
                "customer_id": customer_id,
                "value": value,
                "due_date": due_date,
                "pix_code": payment.get("pixQrCodeId"),  # ID do QR Code (se disponível)
                "pix_copia_cola": pix_copia_cola,
                "invoice_url": payment.get("invoiceUrl"),
                "status": payment.get("status", "PENDING"),
            }
        else:
            print(f"Erro ao criar pagamento Pix: {response.status_code} - {response.text}")
            raise Exception(f"Erro ao criar pagamento Pix: {response.text}")
    except Exception as e:
        print(f"Erro ao criar pagamento Pix: {e}")
        raise

def get_payment_info(payment_id: str) -> Optional[Dict]:
    """Busca informações de um pagamento no Asaas"""
    try:
        response = requests.get(
            f"{get_api_url()}/payments/{payment_id}",
            headers=get_headers()
        )
        
        if response.status_code == 200:
            return response.json()
        return None
    except Exception as e:
        print(f"Erro ao buscar payment info: {e}")
        return None

def get_pix_qr_code(payment_id: str) -> Optional[str]:
    """Busca o QR Code Pix usando o endpoint específico do Asaas"""
    try:
        # Tentar diferentes formatos de endpoint
        endpoints = [
            f"{get_api_url()}/payments/{payment_id}/pixQrCode",
            f"{get_api_url()}/payments/{payment_id}/pixQRCode",
            f"{get_api_url()}/payments/{payment_id}/pix-qr-code",
        ]
        
        for endpoint in endpoints:
            try:
                response = requests.get(endpoint, headers=get_headers())
                
                if response.status_code == 200:
                    qr_data = response.json()
                    print(f"Resposta do endpoint pixQrCode ({endpoint}): {qr_data}")
                    # O endpoint retorna o código Pix no campo "payload"
                    pix_code = qr_data.get("payload") or qr_data.get("pixCopiaECola") or qr_data.get("encodedImage")
                    if pix_code:
                        return pix_code
                elif response.status_code != 404:
                    print(f"Erro ao buscar QR Code Pix no endpoint {endpoint}: {response.status_code} - {response.text}")
            except Exception as e:
                print(f"Erro ao tentar endpoint {endpoint}: {e}")
                continue
        
        return None
    except Exception as e:
        print(f"Erro ao buscar QR Code Pix: {e}")
        return None

def generate_qr_code(pix_code: str) -> BytesIO:
    """Gera QR Code a partir do código Pix
    
    Args:
        pix_code: Código Pix (Copia e Cola)
    
    Returns:
        BytesIO com a imagem do QR Code
    """
    try:
        # Criar QR Code
        qr = qrcode.QRCode(
            version=1,
            error_correction=qrcode.constants.ERROR_CORRECT_L,
            box_size=10,
            border=4,
        )
        qr.add_data(pix_code)
        qr.make(fit=True)
        
        # Criar imagem
        img = qr.make_image(fill_color="black", back_color="white")
        
        # Converter para BytesIO
        img_bytes = BytesIO()
        img.save(img_bytes, format='PNG')
        img_bytes.seek(0)
        
        return img_bytes
    except Exception as e:
        print(f"Erro ao gerar QR Code: {e}")
        raise

def check_payment_status(payment_id: str) -> Optional[str]:
    """Verifica o status de um pagamento
    
    Returns:
        Status do pagamento (PENDING, RECEIVED, CONFIRMED, OVERDUE, etc)
    """
    try:
        payment_info = get_payment_info(payment_id)
        if payment_info:
            return payment_info.get("status")
        return None
    except Exception as e:
        print(f"Erro ao verificar status do pagamento: {e}")
        return None

def convert_pix_to_subscription(payment_id: str, telegram_id: int, plan_type: str) -> Optional[Dict]:
    """Converte um pagamento Pix confirmado em assinatura recorrente
    
    Args:
        payment_id: ID do pagamento Pix
        telegram_id: ID do Telegram do usuário
        plan_type: 'monthly' ou 'yearly'
    
    Returns:
        Dict com informações da assinatura criada
    """
    try:
        import asaas_service
        
        # Buscar informações do pagamento
        payment_info = get_payment_info(payment_id)
        if not payment_info:
            return None
        
        customer_id = payment_info.get("customer")
        value = payment_info.get("value")
        
        # Determinar ciclo
        if plan_type == "monthly":
            cycle = "MONTHLY"
        elif plan_type == "yearly":
            cycle = "YEARLY"
        else:
            return None
        
        # Criar assinatura recorrente
        subscription_data = {
            "customer": customer_id,
            "billingType": "PIX",  # Manter Pix para renovações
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
            
            # Atualizar no banco de dados
            from database import update_subscription_by_customer
            from datetime import datetime
            
            next_due_date = datetime.now() + timedelta(days=30 if plan_type == "monthly" else 365)
            
            update_subscription_by_customer(
                asaas_customer_id=customer_id,
                asaas_subscription_id=subscription.get("id"),
                status="active",
                current_period_end=next_due_date,
                grace_period_until=None
            )
            
            return {
                "subscription_id": subscription.get("id"),
                "customer_id": customer_id,
                "status": subscription.get("status", "ACTIVE"),
            }
        
        return None
    except Exception as e:
        print(f"Erro ao converter Pix em assinatura: {e}")
        return None

