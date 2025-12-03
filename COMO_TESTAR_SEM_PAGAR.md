# 🧪 Como Testar o Bot Sem Pagar

## 🎯 Opção 1: Usar Modo Sandbox do Asaas (RECOMENDADO)

O Asaas oferece um ambiente de **sandbox** onde você pode testar tudo sem processar pagamentos reais!

### Passo 1: Obter Chave de API do Sandbox

1. **Acesse o painel do Asaas:**
   - https://www.asaas.com
   - Faça login na sua conta

2. **Vá em Integrações → API:**
   - No menu lateral, clique em **"Integrações"**
   - Depois clique em **"API"**

3. **Gere uma chave de API de SANDBOX:**
   - Procure pela opção **"Ambiente de Testes"** ou **"Sandbox"**
   - Clique em **"Gerar nova chave"** ou **"Criar chave de teste"**
   - A chave começará com `$aact_YTU_` ou similar (não `$aact_prod_`)

4. **Copie a chave completa**

### Passo 2: Configurar no .env

Edite o arquivo `.env` e altere:

```bash
# De:
ASAAS_API_KEY=$aact_prod_000MzkwODA2MWY2OGM3MWRlMDU2NWM3MzJlNzZmNGZhZGY6OjgzMjBmMWYzLTk5MTgtNDY3Ny04ZDEzLWU5ZDEyZjk2MDc2Yjo6JGFhY2hfODQ0ZWY0NTUtOTZlMi00YzBkLWFhYjctYjVjOWU2NzIxZjA5
ASAAS_SANDBOX=false

# Para:
ASAAS_API_KEY=$aact_YTU_sua_chave_sandbox_aqui
ASAAS_SANDBOX=true
```

### Passo 3: Testar

1. **Reinicie o bot:**
   ```bash
   python main.py
   ```

2. **No Telegram, teste:**
   - `/start` - Ver planos
   - Escolher um plano
   - Escolher Pix ou Checkout
   - **Os pagamentos serão simulados!** Não será cobrado de verdade

3. **Para simular pagamento confirmado:**
   - No painel do Asaas Sandbox, você pode aprovar pagamentos manualmente
   - Ou usar webhooks de teste

---

## 🎯 Opção 2: Criar Dados de Teste no Banco (SIMULAÇÃO COMPLETA)

Se você quer testar os comandos sem nem criar pagamentos, pode inserir dados de teste diretamente no banco:

### Criar Script de Teste

Crie um arquivo `criar_teste.py`:

```python
from database import create_or_update_user, update_subscription_by_customer
from datetime import datetime, timedelta

# Substitua pelo seu Telegram ID
TELEGRAM_ID_TESTE = 123456789  # Seu ID do Telegram

# Criar usuário de teste
user = create_or_update_user(
    telegram_id=TELEGRAM_ID_TESTE,
    asaas_customer_id="cus_teste_123",
    name="Usuário Teste",
    cpf_cnpj="12345678900",
    email="teste@exemplo.com"
)

# Criar assinatura ativa de teste
update_subscription_by_customer(
    asaas_customer_id="cus_teste_123",
    asaas_subscription_id="sub_teste_123",
    status="active",
    current_period_end=datetime.utcnow() + timedelta(days=30),
    grace_period_until=None
)

print("✅ Usuário e assinatura de teste criados!")
print(f"Use /status no bot para verificar")
```

### Executar:

```bash
python criar_teste.py
```

Depois teste os comandos:
- `/status` - Verá assinatura ativa
- `/minhaconta` - Verá informações do teste
- `/start` - Verá link do grupo (se tiver assinatura)

---

## 🎯 Opção 3: Usar Valores Mínimos (R$ 0,01)

Configure valores mínimos no `.env` para testar com valores reais muito baixos:

```bash
ASAAS_PRICE_MONTHLY=0.01
ASAAS_PRICE_YEARLY=0.10
```

⚠️ **Atenção:** Isso ainda processará pagamentos reais (mesmo que pequenos).

---

## 📋 Checklist de Testes

### Testar Comandos:
- [ ] `/start` - Deve mostrar planos
- [ ] `/status` - Deve mostrar status (sem assinatura inicialmente)
- [ ] `/minhaconta` - Deve mostrar informações da conta
- [ ] `/ajuda` - Deve listar comandos

### Testar Fluxo de Pagamento (Sandbox):
- [ ] Escolher plano mensal
- [ ] Escolher Pix
- [ ] Enviar CPF/CNPJ
- [ ] Receber QR Code (simulado)
- [ ] Escolher checkout
- [ ] Receber link de pagamento (simulado)

### Testar Após "Pagamento":
- [ ] Criar assinatura de teste no banco
- [ ] `/status` - Deve mostrar assinatura ativa
- [ ] `/start` - Deve mostrar link do grupo
- [ ] Solicitar entrada no grupo (deve ser aprovado)

---

## 🔍 Como Verificar se Está em Sandbox

Execute:

```bash
python -c "from dotenv import load_dotenv; import os; load_dotenv(); print('SANDBOX:', os.getenv('ASAAS_SANDBOX')); print('API Key:', os.getenv('ASAAS_API_KEY')[:25] + '...')"
```

Se mostrar:
- `SANDBOX: true` ✅ Está em modo teste
- `SANDBOX: false` ❌ Está em produção

---

## 💡 Dicas

1. **Use Sandbox para desenvolvimento:** Sempre teste primeiro no sandbox
2. **Mude para produção apenas quando:** Estiver tudo funcionando e pronto para usuários reais
3. **Dados de teste:** Você pode criar múltiplos usuários de teste no banco
4. **Limpar dados:** Se quiser limpar dados de teste, delete o arquivo `bot.db` (SQLite) ou limpe as tabelas no PostgreSQL

---

## 🆘 Problemas Comuns

### Erro: "Chave de API não pertence a este ambiente"
- **Causa:** Chave de produção com `ASAAS_SANDBOX=true`
- **Solução:** Use chave de sandbox ou mude para `ASAAS_SANDBOX=false`

### Não consigo gerar chave de sandbox
- **Causa:** Pode não estar disponível em todas as contas
- **Solução:** Use a Opção 2 (criar dados de teste no banco)

### Pagamentos não são simulados
- **Causa:** Pode estar usando chave de produção
- **Solução:** Verifique se `ASAAS_SANDBOX=true` e use chave de sandbox

---

**Pronto!** Agora você pode testar tudo sem pagar! 🎉

