# Guia Completo: Configuração de Domínio para Webhooks

## Por que preciso de um domínio?

O Asaas precisa enviar notificações (webhooks) para o seu bot quando ocorrem eventos como:
- Pagamento confirmado
- Pagamento em atraso
- Assinatura cancelada
- etc.

Essas notificações são enviadas via HTTP POST para uma URL pública. Por isso, seu bot precisa estar acessível na internet.

## Opções de Configuração

### 🧪 Opção 1: Desenvolvimento/Testes (Túnel Local)

**Ideal para:** Testar o bot antes de colocar em produção

#### Usando ngrok (Mais Popular)

1. **Instalar ngrok:**
   - Windows: Baixe em [ngrok.com/download](https://ngrok.com/download)
   - Ou via chocolatey: `choco install ngrok`
   - Ou via scoop: `scoop install ngrok`

2. **Executar o bot:**
   ```bash
   python main.py
   ```
   O bot estará rodando na porta 5000 (Flask para webhooks)

3. **Em outro terminal, iniciar ngrok:**
   ```bash
   ngrok http 5000
   ```

4. **Copiar a URL gerada:**
   ```
   Forwarding  https://abc123def456.ngrok.io -> http://localhost:5000
   ```

5. **Configurar no Asaas:**
   - Painel Asaas → Integrações → Webhooks
   - URL: `https://abc123def456.ngrok.io/webhook/asaas`
   - Selecione os eventos necessários

6. **Configurar no .env:**
   ```bash
   WEBHOOK_URL=https://abc123def456.ngrok.io
   ```

⚠️ **Limitação**: URLs gratuitas do ngrok mudam a cada reinício. Para produção, use um domínio fixo.

#### Usando Cloudflare Tunnel (Gratuito, URL Fixa) ⭐ RECOMENDADO

**Veja o tutorial completo em [CLOUDFLARE_TUNNEL_TUTORIAL.md](CLOUDFLARE_TUNNEL_TUTORIAL.md)**

**Resumo rápido:**
1. Instalar: `choco install cloudflared`
2. Autenticar: `cloudflared tunnel login`
3. Criar tunnel: `cloudflared tunnel create telegram-bot`
4. Configurar: Criar `config.yml` em `C:\Users\SeuUsuario\.cloudflared\`
5. Executar: `cloudflared tunnel run telegram-bot`
6. Usar URL gerada no Asaas

**Vantagens:**
- ✅ URL fixa (não muda como ngrok)
- ✅ Gratuito e sem limites
- ✅ Mais estável para produção
- ✅ HTTPS automático

#### Usando localtunnel (Alternativa)

```bash
# Instalar Node.js primeiro, depois:
npx localtunnel --port 5000
```

### 🚀 Opção 2: Produção (Domínio Próprio)

**Ideal para:** Bot em produção com usuários reais

#### Sub-opção A: Servidor VPS (Mais Controle)

**Requisitos:**
- Servidor VPS (DigitalOcean, AWS EC2, Linode, etc.)
- Domínio próprio (ou subdomínio)
- SSL/HTTPS (Let's Encrypt gratuito)

**Passos:**

1. **Configurar servidor:**
   ```bash
   # Instalar Nginx
   sudo apt install nginx
   
   # Instalar Certbot (SSL)
   sudo apt install certbot python3-certbot-nginx
   ```

2. **Configurar Nginx:**
   Crie `/etc/nginx/sites-available/telegram-bot`:
   ```nginx
   server {
       listen 80;
       server_name seu-dominio.com;
       
       location / {
           proxy_pass http://localhost:5000;
           proxy_set_header Host $host;
           proxy_set_header X-Real-IP $remote_addr;
           proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
           proxy_set_header X-Forwarded-Proto $scheme;
       }
   }
   ```

3. **Ativar configuração:**
   ```bash
   sudo ln -s /etc/nginx/sites-available/telegram-bot /etc/nginx/sites-enabled/
   sudo nginx -t
   sudo systemctl reload nginx
   ```

4. **Configurar SSL:**
   ```bash
   sudo certbot --nginx -d seu-dominio.com
   ```

5. **Configurar no .env:**
   ```bash
   WEBHOOK_URL=https://seu-dominio.com
   ```

6. **Configurar no Asaas:**
   - URL: `https://seu-dominio.com/webhook/asaas`

#### Sub-opção B: Plataformas Cloud (Mais Simples)

**Railway (Recomendado - Grátis para começar):**

1. Acesse [railway.app](https://railway.app)
2. Conecte seu repositório GitHub
3. Railway fornece URL automática: `seu-projeto.railway.app`
4. Configure no Asaas: `https://seu-projeto.railway.app/webhook/asaas`
5. Configure no .env: `WEBHOOK_URL=https://seu-projeto.railway.app`

**Render:**

1. Acesse [render.com](https://render.com)
2. Crie novo Web Service
3. Conecte repositório
4. Render fornece URL: `seu-projeto.onrender.com`
5. Configure similar ao Railway

**Heroku:**

1. Acesse [heroku.com](https://heroku.com)
2. Crie novo app
3. Heroku fornece URL: `seu-projeto.herokuapp.com`
4. Configure similar

## Configuração Final

### 1. Arquivo .env

```bash
# Para desenvolvimento (ngrok)
WEBHOOK_URL=https://abc123.ngrok.io

# Para produção (domínio próprio)
WEBHOOK_URL=https://seu-dominio.com

# Porta do Flask (padrão 5000)
WEBHOOK_PORT=5000
```

### 2. Painel do Asaas

1. **Integrações** → **Webhooks** → **Adicionar Webhook**
2. **URL**: `{WEBHOOK_URL}/webhook/asaas`
   - Exemplo: `https://seu-dominio.com/webhook/asaas`
3. **Eventos** (selecione todos):
   - ✅ PAYMENT_CONFIRMED
   - ✅ PAYMENT_RECEIVED
   - ✅ PAYMENT_OVERDUE
   - ✅ PAYMENT_DELETED
   - ✅ SUBSCRIPTION_CREATED
   - ✅ SUBSCRIPTION_UPDATED
   - ✅ SUBSCRIPTION_DELETED

### 3. Testar Webhook

**Método 1: Via Painel Asaas**
- Após criar o webhook, o Asaas envia um evento de teste
- Verifique os logs do bot para confirmar recebimento

**Método 2: Via cURL**
```bash
curl -X POST https://seu-dominio.com/webhook/asaas \
  -H "Content-Type: application/json" \
  -d '{"event":"PAYMENT_CONFIRMED","payment":{"id":"test"}}'
```

**Método 3: Verificar Logs**
```bash
# No terminal onde o bot está rodando, você verá:
# "Webhook do Asaas recebido" ou erros se houver problema
```

## Troubleshooting

### Webhook não está sendo recebido

1. **Verificar se o bot está rodando:**
   ```bash
   python main.py
   ```

2. **Verificar se a porta está acessível:**
   ```bash
   # Testar localmente
   curl http://localhost:5000/health
   ```

3. **Verificar URL no Asaas:**
   - Deve ser exatamente: `https://seu-dominio.com/webhook/asaas`
   - Deve usar HTTPS (não HTTP)
   - Sem barra no final

4. **Verificar firewall:**
   - Porta 5000 deve estar aberta
   - Se usar Nginx, porta 80/443 deve estar aberta

5. **Verificar logs do Asaas:**
   - Painel Asaas → Webhooks → Ver histórico de tentativas
   - Verifique se há erros (404, 500, etc.)

### Erro 404 Not Found

- Verifique se a rota está correta: `/webhook/asaas`
- Verifique se o Flask está rodando na porta 5000
- Verifique se o Nginx está redirecionando corretamente

### Erro SSL/HTTPS

- Certifique-se de usar HTTPS na URL do webhook
- Se usar ngrok, a URL já vem com HTTPS
- Se usar servidor próprio, configure SSL com Let's Encrypt

## Resumo Rápido

**Para Testes:**
```bash
# 1. Instalar ngrok
# 2. Rodar bot: python main.py
# 3. Rodar ngrok: ngrok http 5000
# 4. Copiar URL do ngrok
# 5. Configurar no Asaas e no .env
```

**Para Produção:**
```bash
# 1. Ter servidor VPS ou usar Railway/Render
# 2. Configurar domínio e SSL
# 3. Configurar WEBHOOK_URL no .env
# 4. Configurar URL no Asaas
```

