"""
Script para criar dados de teste no banco de dados
Permite testar comandos sem precisar fazer pagamentos reais
"""
from database import create_or_update_user, update_subscription_by_customer
from datetime import datetime, timedelta

# ⚠️ IMPORTANTE: Substitua pelo seu Telegram ID real
# Para descobrir seu ID, envie uma mensagem para @userinfobot no Telegram
TELEGRAM_ID_TESTE = 123456789  # ⬅️ ALTERE AQUI!

def criar_usuario_teste():
    """Cria um usuário de teste com assinatura ativa"""
    
    print("🔧 Criando usuário de teste...")
    print(f"📱 Telegram ID: {TELEGRAM_ID_TESTE}")
    
    if TELEGRAM_ID_TESTE == 123456789:
        print("\n❌ ERRO: Você precisa alterar TELEGRAM_ID_TESTE no arquivo!")
        print("💡 Para descobrir seu ID do Telegram:")
        print("   1. Abra o Telegram")
        print("   2. Procure por @userinfobot")
        print("   3. Envie /start")
        print("   4. Ele mostrará seu ID")
        return
    
    try:
        # Criar usuário de teste
        user = create_or_update_user(
            telegram_id=TELEGRAM_ID_TESTE,
            asaas_customer_id="cus_teste_123",
            name="Usuário Teste",
            cpf_cnpj="12345678900",
            email="teste@exemplo.com"
        )
        print(f"✅ Usuário criado: ID {user.id}")
        
        # Criar assinatura ativa de teste (válida por 30 dias)
        subscription = update_subscription_by_customer(
            asaas_customer_id="cus_teste_123",
            asaas_subscription_id="sub_teste_123",
            status="active",
            current_period_end=datetime.utcnow() + timedelta(days=30),
            grace_period_until=None
        )
        print(f"✅ Assinatura criada: ID {subscription.id}")
        print(f"📅 Válida até: {subscription.current_period_end.strftime('%d/%m/%Y %H:%M')}")
        
        print("\n" + "="*50)
        print("✅ Dados de teste criados com sucesso!")
        print("="*50)
        print("\n📋 Agora você pode testar:")
        print("   • /status - Ver status da assinatura")
        print("   • /minhaconta - Ver informações da conta")
        print("   • /start - Ver link do grupo (se tiver assinatura)")
        print("\n💡 Para criar outro usuário de teste, altere o TELEGRAM_ID_TESTE")
        
    except Exception as e:
        print(f"\n❌ Erro ao criar dados de teste: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    criar_usuario_teste()

