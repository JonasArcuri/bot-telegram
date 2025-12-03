# 🚀 Migração para Render - Guia Rápido

## 📝 Checklist de Migração

### ✅ Antes de começar

- [ ] Bot funcionando localmente
- [ ] Repositório Git configurado (GitHub/GitLab)
- [ ] Conta no Render criada
- [ ] Banco de dados PostgreSQL configurado (Neon/Supabase)

---

## 🔧 Passo a Passo

### 1️⃣ Preparar Código

✅ **Já está pronto!** O código foi atualizado para:
- Detectar automaticamente se está em produção (webhook) ou desenvolvimento (polling)
- Suportar webhook do Telegram via Flask
- Usar porta do Render automaticamente

### 2️⃣ Fazer Deploy no Render

1. **Acesse:** https://dashboard.render.com
2. **Clique:** "New +" → "Web Service"
3. **Conecte:** Seu repositório Git
4. **Configure:**
   - **Name:** `telegram-bot`
   - **Environment:** `Python 3`
   - **Build Command:** `pip install -r requirements.txt`
   - **Start Command:** `python main.py`

### 3️⃣ Configurar Variáveis de Ambiente

No Render, vá em **"Environment"** e adicione:

```bash
# Telegram
TELEGRAM_BOT_TOKEN=seu_token_do_botfather
TELEGRAM_GROUP_ID=seu_group_id
TELEGRAM_GROUP_LINK=https://t.me/+seu_link
TELEGRAM_SECRET_TOKEN=token_aleatorio_seguro_123

# Asaas
ASAAS_API_KEY=sua_chave_asaas
ASAAS_WEBHOOK_TOKEN=token_aleatorio_seguro_456
ASAAS_SANDBOX=false
ASAAS_PRICE_MONTHLY=19.90
ASAAS_PRICE_YEARLY=119.90

# Database
DATABASE_URL=postgresql://usuario:senha@host:porta/banco

# Server (CONFIGURE APÓS O PRIMEIRO DEPLOY)
WEBHOOK_URL=https://seu-bot-xxxx.onrender.com

# Configurações
GRACE_PERIOD_DAYS=3
```

**⚠️ IMPORTANTE:**
- `WEBHOOK_URL` será preenchida **APÓS** o primeiro deploy (você verá a URL nos logs)
- `TELEGRAM_SECRET_TOKEN` deve ser um token aleatório e seguro

### 4️⃣ Primeiro Deploy

1. Clique em **"Create Web Service"**
2. Aguarde o build completar
3. **Copie a URL** do serviço (ex: `https://telegram-bot-xxxx.onrender.com`)
4. **Atualize** a variável `WEBHOOK_URL` no Render com essa URL
5. **Reinicie** o serviço (ou aguarde o redeploy automático)

### 5️⃣ Configurar Webhook do Telegram

Após o deploy, execute localmente:

```bash
# Configure no seu .env local:
TELEGRAM_BOT_TOKEN=seu_token
WEBHOOK_URL=https://seu-bot-xxxx.onrender.com
TELEGRAM_SECRET_TOKEN=token_aleatorio_seguro_123

# Execute:
python setup_webhook.py
```

Ou via cURL:

```bash
curl -X POST "https://api.telegram.org/bot<SEU_TOKEN>/setWebhook" \
  -H "Content-Type: application/json" \
  -d '{
    "url": "https://seu-bot-xxxx.onrender.com/webhook/telegram",
    "secret_token": "token_aleatorio_seguro_123",
    "allowed_updates": ["message", "callback_query", "chat_join_request"]
  }'
```

### 6️⃣ Configurar Webhook do Asaas

1. Acesse: https://www.asaas.com
2. Vá em **Integrações** → **Webhooks**
3. Clique em **"Adicionar Webhook"**
4. Configure:
   - **URL:** `https://seu-bot-xxxx.onrender.com/webhook/asaas`
   - **Token:** (use o mesmo `ASAAS_WEBHOOK_TOKEN` do Render)
   - **Eventos:** Todos os eventos de pagamento e assinatura

### 7️⃣ Testar

1. Envie `/start` no Telegram
2. Teste os comandos: `/status`, `/minhaconta`, `/ajuda`
3. Teste um pagamento (sandbox)
4. Verifique os logs no Render

---

## 🔍 Verificar se está funcionando

### Verificar Webhook do Telegram

```bash
curl "https://api.telegram.org/bot<SEU_TOKEN>/getWebhookInfo"
```

Deve retornar:
```json
{
  "ok": true,
  "result": {
    "url": "https://seu-bot-xxxx.onrender.com/webhook/telegram",
    "pending_update_count": 0
  }
}
```

### Verificar Health Check

```bash
curl "https://seu-bot-xxxx.onrender.com/health"
```

Deve retornar:
```json
{"status": "ok"}
```

---

## 🛑 Parar Cloudflare Tunnel Local

Após confirmar que o bot está funcionando no Render:

1. **Pare o Cloudflare Tunnel:**
   ```bash
   # Pressione Ctrl+C no terminal onde está rodando
   ```

2. **Pare o bot local:**
   ```bash
   # Pressione Ctrl+C no terminal onde está rodando o bot
   ```

3. **O bot agora está 100% no Render!** 🎉

---

## 📚 Documentação Completa

Para mais detalhes, consulte:
- `DEPLOY_RENDER.md` - Guia completo de deploy
- `GUIA_COMPLETO_WEBHOOKS.md` - Configuração de webhooks

---

## ❓ Troubleshooting

### Bot não responde
- Verifique se o webhook está configurado: `getWebhookInfo`
- Verifique os logs no Render
- Verifique se `TELEGRAM_BOT_TOKEN` está correto

### Webhook do Asaas não funciona
- Verifique se a URL está acessível: `curl https://seu-bot-xxxx.onrender.com/health`
- Verifique se o token está correto
- Verifique os logs no Render

### Erro de conexão com banco
- Verifique se o banco está ativo (não pausado)
- Verifique se `DATABASE_URL` está correto
- Teste a conexão: `python test_db_connection.py`

---

**Pronto!** Seu bot está migrado para o Render! 🚀

