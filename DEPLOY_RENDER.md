# 🚀 Deploy do Bot no Render

## 📋 Pré-requisitos

1. Conta no Render: https://render.com
2. Repositório Git (GitHub, GitLab, etc.)
3. Bot configurado e funcionando localmente

---

## 🔧 Passo 1: Preparar o Código para Produção

### 1.1 Verificar arquivos necessários

Certifique-se de que estes arquivos estão no repositório:
- ✅ `main.py`
- ✅ `requirements.txt`
- ✅ `config.py`
- ✅ `database.py`
- ✅ `bot_handlers.py`
- ✅ `asaas_service.py`
- ✅ `pix_service.py`
- ✅ `webhook_handler.py`
- ✅ `cron_jobs.py`
- ✅ `payment_checker.py`
- ✅ `.gitignore` (com `.env` ignorado)

### 1.2 Criar arquivo `render.yaml` (Opcional)

Crie um arquivo `render.yaml` na raiz do projeto:

```yaml
services:
  - type: web
    name: telegram-bot
    env: python
    buildCommand: pip install -r requirements.txt
    startCommand: python main.py
    envVars:
      - key: PYTHON_VERSION
        value: 3.11.0
```

---

## 🌐 Passo 2: Criar Serviço no Render

### 2.1 Criar novo Web Service

1. Acesse: https://dashboard.render.com
2. Clique em **"New +"** → **"Web Service"**
3. Conecte seu repositório Git
4. Selecione o repositório do bot

### 2.2 Configurar o Serviço

**Nome:** `telegram-bot` (ou o que preferir)

**Configurações:**
- **Environment:** `Python 3`
- **Build Command:** `pip install -r requirements.txt`
- **Start Command:** `python main.py`
- **Plan:** Free (ou pago, se preferir)

---

## 🔐 Passo 3: Configurar Variáveis de Ambiente

No painel do Render, vá em **"Environment"** e adicione:

### Variáveis Obrigatórias:

```bash
# Telegram
TELEGRAM_BOT_TOKEN=seu_token_do_botfather
TELEGRAM_GROUP_ID=seu_group_id
TELEGRAM_GROUP_LINK=https://t.me/+seu_link
TELEGRAM_SECRET_TOKEN=token_secreto_aleatorio_para_webhook

# Asaas
ASAAS_API_KEY=sua_chave_asaas
ASAAS_WEBHOOK_TOKEN=token_seguro_aleatorio
ASAAS_SANDBOX=false
ASAAS_PRICE_MONTHLY=19.90
ASAAS_PRICE_YEARLY=119.90

# Database (Neon ou Supabase)
DATABASE_URL=postgresql://usuario:senha@host:porta/banco

# Server (URL do Render - será preenchida após deploy)
WEBHOOK_URL=https://seu-bot.onrender.com
# PORT é definida automaticamente pelo Render (não precisa configurar)

# Configurações
GRACE_PERIOD_DAYS=3
```

**⚠️ IMPORTANTE:**
- `WEBHOOK_URL` será a URL do seu serviço no Render (ex: `https://telegram-bot-xxxx.onrender.com`)
  - **Configure APÓS o primeiro deploy** (você verá a URL nos logs)
- `TELEGRAM_SECRET_TOKEN` deve ser um token seguro e aleatório (ex: `abc123xyz789`)
- `ASAAS_WEBHOOK_TOKEN` deve ser um token seguro e aleatório
- `PORT` é definida automaticamente pelo Render (não precisa configurar)

---

## 🔄 Passo 4: Atualizar Código para Webhook

O código já está preparado! Mas vamos garantir que está correto:

### 4.1 Verificar `main.py`

O `main.py` já detecta automaticamente se deve usar polling ou webhook baseado na variável `WEBHOOK_URL`.

### 4.2 Configurar Webhook do Telegram

Após o deploy, você precisará configurar o webhook do Telegram:

**Opção 1: Usar script setup_webhook.py (Recomendado)**

O script `setup_webhook.py` já foi criado! Execute localmente:

1. Configure as variáveis no seu `.env` local:
   ```bash
   TELEGRAM_BOT_TOKEN=seu_token
   WEBHOOK_URL=https://seu-bot.onrender.com
   TELEGRAM_SECRET_TOKEN=token_secreto_aleatorio
   ```

2. Execute:
   ```bash
   python setup_webhook.py
   ```

**Opção 2: Via cURL**

```bash
curl -X POST "https://api.telegram.org/bot<SEU_TOKEN>/setWebhook" \
  -H "Content-Type: application/json" \
  -d '{
    "url": "https://seu-bot.onrender.com/webhook/telegram",
    "secret_token": "seu_token_secreto",
    "allowed_updates": ["message", "callback_query", "chat_join_request"]
  }'
```

**Opção 3: Via Python direto**

```python
import requests

BOT_TOKEN = "seu_token"
WEBHOOK_URL = "https://seu-bot.onrender.com"
SECRET_TOKEN = "seu_token_secreto"

response = requests.post(
    f"https://api.telegram.org/bot{BOT_TOKEN}/setWebhook",
    json={
        "url": f"{WEBHOOK_URL}/webhook/telegram",
        "secret_token": SECRET_TOKEN,
        "allowed_updates": ["message", "callback_query", "chat_join_request"]
    }
)
print(response.json())
```

---

## 🔗 Passo 5: Configurar Webhook do Asaas

1. Acesse: https://www.asaas.com
2. Vá em **Integrações** → **Webhooks**
3. Clique em **"Adicionar Webhook"**
4. Configure:
   - **URL:** `https://seu-bot.onrender.com/webhook/asaas`
   - **Token:** (use o mesmo `ASAAS_WEBHOOK_TOKEN` do .env)
   - **Eventos:**
     - ✅ `PAYMENT_CONFIRMED`
     - ✅ `PAYMENT_RECEIVED`
     - ✅ `PAYMENT_OVERDUE`
     - ✅ `PAYMENT_DELETED`
     - ✅ `SUBSCRIPTION_CREATED`
     - ✅ `SUBSCRIPTION_UPDATED`
     - ✅ `SUBSCRIPTION_DELETED`

---

## 📝 Passo 6: Atualizar main.py para Webhook

Vamos garantir que o `main.py` está configurado corretamente para webhook:

O código já está preparado! Mas vamos adicionar suporte a secret_token:

---

## 🧪 Passo 7: Testar

1. **Deploy no Render:**
   - Render fará o build automaticamente
   - Verifique os logs para erros

2. **Verificar Webhook do Telegram:**
   ```bash
   curl "https://api.telegram.org/bot<SEU_TOKEN>/getWebhookInfo"
   ```

3. **Testar o bot:**
   - Envie `/start` no Telegram
   - Deve funcionar normalmente

---

## 🔍 Troubleshooting

### Erro: "Webhook URL must be HTTPS"
- ✅ Render já fornece HTTPS automaticamente
- Verifique se `WEBHOOK_URL` começa com `https://`

### Erro: "Connection refused"
- Verifique se o serviço está rodando no Render
- Verifique os logs no dashboard do Render

### Bot não responde
- Verifique se o webhook está configurado: `getWebhookInfo`
- Verifique os logs do Render
- Verifique se `TELEGRAM_BOT_TOKEN` está correto

### Webhook do Asaas não funciona
- Verifique se a URL está acessível publicamente
- Verifique se o token está correto
- Verifique os logs do Render

---

## 💡 Dicas

1. **Logs:** Sempre verifique os logs no dashboard do Render
2. **Health Check:** O bot tem endpoint `/health` para verificar se está online
3. **Database:** Use Neon ou Supabase (PostgreSQL) para produção
4. **Backup:** Configure backups automáticos do banco de dados

---

## 📚 Próximos Passos

Após o deploy:
1. ✅ Configurar webhook do Telegram
2. ✅ Configurar webhook do Asaas
3. ✅ Testar todos os comandos
4. ✅ Monitorar logs
5. ✅ Configurar alertas (opcional)

---

**Pronto!** Seu bot estará online 24/7 no Render! 🚀

