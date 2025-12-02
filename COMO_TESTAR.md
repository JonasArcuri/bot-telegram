# Como Testar o Bot

## 🚀 Teste Rápido (5 minutos)

### 1. Verificar se o Bot está Rodando

Execute o bot:
```bash
python main.py
```

Você deve ver mensagens como:
```
Running on http://0.0.0.0:5000
Scheduler iniciado
Iniciando bot em modo polling (desenvolvimento)...
```

Se aparecer essas mensagens, o bot está rodando! ✅

---

### 2. Testar no Telegram

1. **Abra o Telegram** no seu celular ou computador
2. **Procure pelo seu bot** (use o username que você configurou no BotFather)
3. **Envie `/start`** para o bot

**Resultado esperado:**
- Se você **NÃO tem assinatura**: O bot deve mostrar botões para escolher plano (Mensal/Anual)
- Se você **TEM assinatura**: O bot deve enviar o link do grupo privado

---

## 📋 Checklist de Testes Completos

### ✅ Teste 1: Comando /start (Sem Assinatura)

**Passos:**
1. Envie `/start` para o bot
2. Verifique se aparece mensagem de boas-vindas
3. Verifique se aparecem botões "📅 Plano Mensal" e "📆 Plano Anual"

**Resultado esperado:**
```
👋 Bem-vindo!

Para acessar o grupo privado, você precisa de uma assinatura ativa.

Escolha um plano:
[📅 Plano Mensal] [📆 Plano Anual]
```

---

### ✅ Teste 2: Botão de Checkout

**Passos:**
1. Clique em "📅 Plano Mensal" ou "📆 Plano Anual"
2. Verifique se aparece link de checkout

**Resultado esperado:**
```
💳 Checkout - Plano Mensal

Clique no botão abaixo para finalizar sua assinatura:

💡 Aceitamos cartão de crédito e Pix!

[🔗 Ir para Checkout]
```

---

### ✅ Teste 3: Verificar Banco de Dados

**Passos:**
1. Após enviar `/start`, verifique se foi criado um registro no banco
2. Abra o arquivo `bot.db` (se usar SQLite) ou verifique no Supabase

**Como verificar (SQLite):**
```bash
# Instalar sqlite3 se não tiver
# Windows: já vem instalado

# Verificar dados
sqlite3 bot.db
.tables
SELECT * FROM users;
SELECT * FROM subscriptions;
.quit
```

---

### ✅ Teste 4: Health Check (Webhook Flask)

**Passos:**
1. Com o bot rodando, abra o navegador
2. Acesse: `http://localhost:5000/health`

**Resultado esperado:**
```json
{"status": "ok"}
```

**OU via terminal:**
```bash
curl http://localhost:5000/health
```

---

### ✅ Teste 5: Webhook do Asaas (Simulação)

**Passos:**
1. Com o bot rodando, simule um webhook do Asaas:

```bash
curl -X POST http://localhost:5000/webhook/asaas \
  -H "Content-Type: application/json" \
  -d '{
    "event": "PAYMENT_CONFIRMED",
    "payment": {
      "id": "pay_test123",
      "customer": "cus_test123",
      "subscription": "sub_test123"
    }
  }'
```

**Resultado esperado:**
- No terminal do bot, você deve ver logs de processamento
- Retorno: `{"status": "success"}`

---

### ✅ Teste 6: Join Request (Grupo Privado)

**Pré-requisitos:**
- Bot deve ser admin do grupo
- Grupo deve ter "Aprovação de entrada obrigatória" ativada

**Passos:**
1. Crie um grupo no Telegram
2. Adicione o bot como administrador com permissão para aprovar join requests
3. Configure o grupo para exigir aprovação
4. Use o link do grupo para pedir entrada
5. Verifique se o bot aprova automaticamente (se tiver assinatura)

**Resultado esperado:**
- Se tiver assinatura ativa: Bot aprova automaticamente
- Se não tiver assinatura: Bot nega e envia mensagem explicando

---

## 🧪 Testes Avançados

### Teste de Assinatura Completa (Com Asaas Sandbox)

**Passos:**
1. Configure `ASAAS_SANDBOX=true` no `.env`
2. Envie `/start` e clique em um plano
3. Complete o checkout no Asaas (modo sandbox)
4. Verifique se recebe mensagem de confirmação
5. Verifique se o link do grupo é enviado

---

### Teste de CRON Job (Remoção de Usuários)

**Passos:**
1. Crie um usuário no banco com assinatura expirada
2. Execute manualmente o job:

```python
# Criar arquivo test_cron.py
from cron_jobs import remove_expired_users
import asyncio

asyncio.run(remove_expired_users())
```

3. Verifique se o usuário foi removido do grupo

---

## 🔍 Verificar Logs

### Logs do Bot

No terminal onde o bot está rodando, você verá:

```
2025-12-02 17:01:16 - telegram.ext._application - INFO - Application started
2025-12-02 17:01:16 - telegram.ext._application - INFO - Bot: @seu_bot (id: 8213108328)
2025-12-02 17:01:16 - __main__ - INFO - Scheduler iniciado
```

### Logs de Erros

Se houver erros, aparecerão no terminal. Exemplos:

```
ERROR - Erro ao processar payment_confirmed: ...
WARNING - Webhook do Asaas com token inválido
```

---

## 🐛 Troubleshooting

### Bot não responde

**Soluções:**
1. Verifique se o bot está rodando: `python main.py`
2. Verifique se o token está correto no `.env`
3. Verifique logs para erros
4. Teste o token diretamente:

```python
from telegram import Bot
bot = Bot(token="SEU_TOKEN")
print(bot.get_me())
```

---

### Botões não aparecem

**Soluções:**
1. Verifique se está usando a versão correta do python-telegram-bot
2. Verifique se o handler está registrado no `main.py`
3. Verifique logs para erros

---

### Webhook não funciona

**Soluções:**
1. Verifique se o Flask está rodando na porta 5000
2. Teste o health check: `curl http://localhost:5000/health`
3. Verifique se a URL está correta no Asaas
4. Verifique logs do Flask

---

## 📊 Resumo dos Testes

| Teste | Como Fazer | Resultado Esperado |
|-------|------------|-------------------|
| **/start** | Enviar `/start` no Telegram | Mensagem de boas-vindas ou link do grupo |
| **Checkout** | Clicar em botão de plano | Link de checkout do Asaas |
| **Health** | `curl http://localhost:5000/health` | `{"status": "ok"}` |
| **Webhook** | `curl -X POST http://localhost:5000/webhook/asaas ...` | `{"status": "success"}` |
| **Join Request** | Pedir entrada no grupo | Aprovação ou negação automática |

---

## ✅ Checklist Final

Antes de considerar tudo funcionando:

- [ ] Bot responde ao `/start`
- [ ] Botões de checkout aparecem
- [ ] Link de checkout funciona
- [ ] Health check retorna OK
- [ ] Webhook do Asaas processa eventos
- [ ] Join requests são aprovados/negados corretamente
- [ ] Banco de dados salva dados corretamente
- [ ] Logs não mostram erros críticos

---

## 🎯 Próximos Passos Após Testes

1. ✅ Testes básicos passando
2. ✅ Configurar webhook do Asaas em produção
3. ✅ Testar pagamento real (modo sandbox primeiro)
4. ✅ Configurar domínio para webhooks
5. ✅ Colocar em produção

---

**Dúvidas?** Verifique os logs do bot para identificar problemas específicos!

