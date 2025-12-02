# Guia de Configuração - Bot Telegram com Asaas

## 1. Configuração do Telegram

### Criar o Bot
1. Abra o [BotFather](https://t.me/botfather) no Telegram
2. Envie `/newbot` e siga as instruções
3. Copie o token gerado (formato: `123456789:ABCdefGHIjklMNOpqrsTUVwxyz`)

### Configurar o Grupo Privado
1. Crie um grupo no Telegram
2. Adicione o bot como administrador com permissão para:
   - Aprovar solicitações de entrada
   - Banir/desbanir membros
3. Configure o grupo para "Aprovação de entrada obrigatória":
   - Vá em Configurações do Grupo → Permissões
   - Ative "Aprovação de entrada obrigatória"
4. Obtenha o ID do grupo ou crie um link de convite:
   - **Opção 1 (ID)**: Use o bot [@userinfobot](https://t.me/userinfobot) para obter o ID numérico
   - **Opção 2 (Link)**: Crie um link de convite no grupo e use esse link

## 2. Configuração do Asaas

### Criar Conta no Asaas
1. Acesse [Asaas.com](https://www.asaas.com) e crie uma conta
2. Complete o cadastro e verificação da conta
3. Acesse o painel administrativo

### Obter Chave de API
1. No painel do Asaas, vá em **Integrações** → **API**
2. Gere uma nova chave de API
3. Copie a chave (formato: `$aact_xxxxx`)
4. **Importante**: Guarde a chave com segurança, ela não será exibida novamente

### Configurar Webhook

**IMPORTANTE**: O Asaas precisa enviar webhooks para uma URL pública acessível na internet. Você tem duas opções:

#### Opção 1: Desenvolvimento/Testes (Túnel Local)

Para testar localmente sem ter um domínio próprio, use um serviço de túnel:

**⭐ Usando Cloudflare Tunnel (RECOMENDADO):**

Veja o tutorial completo em: **[CLOUDFLARE_TUNNEL_TUTORIAL.md](CLOUDFLARE_TUNNEL_TUTORIAL.md)**

**Resumo rápido:**
1. Instale: `choco install cloudflared`
2. Autentique: `cloudflared tunnel login`
3. Crie tunnel: `cloudflared tunnel create telegram-bot`
4. Configure arquivo `config.yml`
5. Execute: `cloudflared tunnel run telegram-bot`
6. Use a URL gerada no Asaas

**Vantagens:**
- ✅ URL fixa (não muda)
- ✅ Gratuito e sem limites
- ✅ Mais estável
- ✅ HTTPS automático

**Alternativas:**
- **ngrok**: [ngrok.com/download](https://ngrok.com/download) - `ngrok http 5000` (URL muda a cada reinício)
- **localtunnel**: `npx localtunnel --port 5000`

#### Opção 2: Produção (Domínio Próprio)

Para produção, você precisa de:
1. **Servidor VPS** (DigitalOcean, AWS, etc.) OU
2. **Serviço Cloud** (Railway, Render, Heroku, etc.)

**Configuração no Servidor:**
1. Configure um domínio apontando para seu servidor
2. Configure SSL/HTTPS (Let's Encrypt gratuito)
3. Configure reverse proxy (Nginx) apontando para porta 5000
4. No `.env`, configure: `WEBHOOK_URL=https://seu-dominio.com`

**Configuração no Asaas:**
1. No painel do Asaas, vá em **Integrações** → **Webhooks**
2. Clique em **Adicionar Webhook**
3. URL do endpoint: `https://seu-dominio.com/webhook/asaas`
4. Selecione os eventos:
   - `PAYMENT_CONFIRMED`
   - `PAYMENT_RECEIVED`
   - `PAYMENT_OVERDUE`
   - `PAYMENT_DELETED`
   - `SUBSCRIPTION_CREATED`
   - `SUBSCRIPTION_UPDATED`
   - `SUBSCRIPTION_DELETED`
5. (Opcional) Configure um token de segurança em `ASAAS_WEBHOOK_TOKEN` no `.env`

### Definir Preços
Os preços são configurados diretamente no arquivo `.env`:
- `ASAAS_PRICE_MONTHLY`: Valor do plano mensal (ex: 29.90)
- `ASAAS_PRICE_YEARLY`: Valor do plano anual (ex: 299.90)

### Modo Sandbox (Testes)
Para testar sem processar pagamentos reais:
- Configure `ASAAS_SANDBOX=true` no `.env`
- Use a API de sandbox: `https://sandbox.asaas.com/api/v3`

### Métodos de Pagamento
O Asaas suporta nativamente:
- **Cartão de Crédito/Débito**
- **Pix** (pagamento instantâneo)
- **Boleto Bancário** (opcional)

## 3. Configuração do Ambiente

### Criar arquivo .env
Copie o exemplo e preencha:

```bash
# Telegram Bot
TELEGRAM_BOT_TOKEN=seu_token_do_botfather
TELEGRAM_GROUP_ID=-1001234567890  # ID numérico do grupo
TELEGRAM_GROUP_LINK=https://t.me/joinchat/xxxxx  # OU link de convite (opcional, mas recomendado)

# Asaas
ASAAS_API_KEY=$aact_xxxxx  # Chave de API do Asaas
ASAAS_WEBHOOK_TOKEN=token_opcional  # Token para validar webhooks (opcional)
ASAAS_SANDBOX=false  # true para usar ambiente de testes
ASAAS_PRICE_MONTHLY=29.90  # Valor do plano mensal
ASAAS_PRICE_YEARLY=299.90  # Valor do plano anual

# Database
DATABASE_URL=sqlite:///bot.db  # SQLite local (ou PostgreSQL em produção)

# Server (para webhooks)
WEBHOOK_URL=https://seu-dominio.com  # URL pública do servidor
WEBHOOK_PORT=8443  # Porta para webhook do Telegram (opcional)

# Configurações
GRACE_PERIOD_DAYS=3  # Dias de carência após falha de pagamento
```

## 4. Instalação

```bash
# Instalar dependências
pip install -r requirements.txt

# Executar o bot
python main.py
```

## 5. Configuração de Domínio para Webhooks

**⚠️ IMPORTANTE**: O Asaas precisa enviar webhooks para uma URL pública. 

**📖 Veja o guia completo em [GUIA_COMPLETO_WEBHOOKS.md](GUIA_COMPLETO_WEBHOOKS.md)** - Este guia cobre tudo: testes, produção, Cloudflare Tunnel, ngrok, VPS, e troubleshooting.

**Resumo rápido:**

- **Para testes rápidos**: Use ngrok (`ngrok http 5000`)
- **Para testes com URL fixa**: Use Cloudflare Tunnel (recomendado)
- **Para produção**: Use Cloudflare Tunnel ou servidor VPS/Cloud

No painel do Asaas, configure o webhook com: `https://seu-dominio.com/webhook/asaas`

## 6. Deploy em Produção

### Opções de Deploy

#### Opção 1: Servidor VPS (Recomendado)
- Use um servidor com Python 3.8+
- Configure um reverse proxy (Nginx) apontando para a porta 5000 (Flask)
- Use SSL/HTTPS (Let's Encrypt) para webhooks
- Execute o bot como serviço (systemd)

#### Opção 2: Plataformas Cloud
- **Heroku**: Configure variáveis de ambiente e deploy
- **Railway**: Similar ao Heroku
- **DigitalOcean App Platform**: Suporta Python e webhooks

### Configurar como Serviço (Linux)

Crie `/etc/systemd/system/telegram-bot.service`:

```ini
[Unit]
Description=Telegram Bot com Stripe
After=network.target

[Service]
Type=simple
User=seu-usuario
WorkingDirectory=/caminho/para/bot-telegram
Environment="PATH=/caminho/para/venv/bin"
ExecStart=/caminho/para/venv/bin/python main.py
Restart=always

[Install]
WantedBy=multi-user.target
```

Ativar:
```bash
sudo systemctl enable telegram-bot
sudo systemctl start telegram-bot
```

## 6. Testes

### Testar o Bot
1. Envie `/start` para o bot
2. Verifique se aparece opção de checkout
3. Complete um pagamento de teste no Stripe
4. Verifique se recebe link do grupo
5. Teste join request no grupo

### Testar Webhooks
1. Use o modo sandbox do Asaas para testes
2. Configure `ASAAS_SANDBOX=true` no `.env`
3. Realize pagamentos de teste no painel do Asaas
4. Verifique se os webhooks estão sendo recebidos no servidor

## 7. Monitoramento

- Logs do bot aparecem no console
- Verifique logs do Stripe Dashboard para webhooks
- Monitore o banco de dados para assinaturas
- Configure alertas para erros críticos

## Troubleshooting

### Bot não responde
- Verifique se o token está correto
- Confirme que o bot está rodando
- Verifique logs para erros

### Webhooks não funcionam
- Confirme que a URL está acessível publicamente
- Verifique o token do webhook (se configurado)
- Teste com o modo sandbox primeiro
- Verifique os logs do servidor para erros

### Join requests não são aprovados
- Confirme que o bot é admin do grupo
- Verifique permissões do bot
- Confirme que a assinatura está ativa no banco

### Usuários não são removidos
- Verifique se o CRON job está rodando
- Confirme que o bot tem permissão para banir
- Verifique logs do scheduler
- Confirme que as assinaturas estão sendo atualizadas corretamente no banco

