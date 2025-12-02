# Guia Completo: Configuração de Domínio e Webhooks

Este guia cobre **tudo** que você precisa para configurar webhooks do Asaas, tanto para **testes** quanto para **produção**.

---

## 📋 Índice

1. [Por que preciso de um domínio?](#por-que-preciso-de-um-dominio)
2. [Opção 1: Cloudflare Tunnel (Recomendado)](#opção-1-cloudflare-tunnel-recomendado)
3. [Opção 2: ngrok (Alternativa Rápida)](#opção-2-ngrok-alternativa-rápida)
4. [Opção 3: Produção com Domínio Próprio](#opção-3-produção-com-domínio-próprio)
5. [Configuração no Asaas](#configuração-no-asaas)
6. [Configuração no Bot](#configuração-no-bot)
7. [Testes e Validação](#testes-e-validação)
8. [Troubleshooting](#troubleshooting)

---

## Por que preciso de um domínio?

O Asaas precisa enviar notificações (webhooks) para o seu bot quando ocorrem eventos como:
- ✅ Pagamento confirmado
- ⚠️ Pagamento em atraso
- ❌ Assinatura cancelada
- 📝 Assinatura criada/atualizada

Essas notificações são enviadas via HTTP POST para uma URL pública. Por isso, seu bot precisa estar acessível na internet.

**Requisito:** A URL deve ser **HTTPS** (não HTTP) e acessível publicamente.

---

## Opção 1: Cloudflare Tunnel (Recomendado) ⭐

### ✅ Vantagens

- URL fixa (não muda como ngrok)
- Gratuito e sem limites
- HTTPS automático
- Mais estável para produção
- Funciona localmente sem servidor

### 🚀 Início Rápido (5 minutos - Para Testes)

**Sem domínio próprio:**

```bash
# 1. Instalar (Windows)
choco install cloudflared

# 2. Autenticar (abre navegador)
cloudflared tunnel login

# 3. Criar tunnel rápido
cloudflared tunnel --url http://localhost:5000
```

**Resultado:** Você receberá uma URL como `https://abc123.trycloudflare.com`

**Use no Asaas:** `https://abc123.trycloudflare.com/webhook/asaas`

⚠️ **Nota:** Esta URL muda a cada execução. Para URL fixa, veja a seção abaixo.

---

### 📖 Configuração Completa (URL Fixa)

#### Passo 1: Criar Conta no Cloudflare

1. Acesse [dash.cloudflare.com/sign-up](https://dash.cloudflare.com/sign-up)
2. Crie uma conta gratuita
3. Faça login no painel

#### Passo 2: Adicionar Domínio (Opcional)

**Opção A: Com domínio próprio**
1. No painel, clique em **"Add a Site"**
2. Digite seu domínio (ex: `meudominio.com`)
3. Escolha plano **Free**
4. Altere nameservers no seu registrador
5. Aguarde propagação (algumas horas)

**Opção B: Sem domínio (usar trycloudflare.com)**
- Pule esta etapa e use o método rápido acima

#### Passo 3: Instalar Cloudflared

**Windows - Via Chocolatey:**
```powershell
# Se não tem Chocolatey, instale primeiro (PowerShell como Admin):
Set-ExecutionPolicy Bypass -Scope Process -Force; [System.Net.ServicePointManager]::SecurityProtocol = [System.Net.ServicePointManager]::SecurityProtocol -bor 3072; iex ((New-Object System.Net.WebClient).DownloadString('https://community.chocolatey.org/install.ps1'))

# Instalar cloudflared
choco install cloudflared
```

**Windows - Download Manual:**
1. Acesse: https://github.com/cloudflare/cloudflared/releases
2. Baixe `cloudflared-windows-amd64.exe`
3. Renomeie para `cloudflared.exe`
4. Coloque em `C:\cloudflared\`
5. Adicione ao PATH do Windows

**Verificar instalação:**
```bash
cloudflared --version
```

#### Passo 4: Autenticar no Cloudflare

```bash
cloudflared tunnel login
```

Isso abrirá seu navegador. Selecione o domínio e autorize. Um certificado será salvo em `C:\Users\SeuUsuario\.cloudflared\cert.pem`

#### Passo 5: Criar Tunnel Nomeado

```bash
cloudflared tunnel create telegram-bot
```

Anote o ID do tunnel que será exibido.

#### Passo 6: Configurar Tunnel

Crie o arquivo: `C:\Users\SeuUsuario\.cloudflared\config.yml`

**Se você TEM domínio próprio:**
```yaml
tunnel: telegram-bot
credentials-file: C:\Users\SeuUsuario\.cloudflared\<TUNNEL_ID>.json

ingress:
  - hostname: bot.seudominio.com
    service: http://localhost:5000
  - service: http_status:404
```

**Se você NÃO TEM domínio próprio:**
```yaml
tunnel: telegram-bot
credentials-file: C:\Users\SeuUsuario\.cloudflared\<TUNNEL_ID>.json

ingress:
  - service: http://localhost:5000
```

#### Passo 7: Configurar DNS (Se tiver domínio)

```bash
cloudflared tunnel route dns telegram-bot bot.seudominio.com
```

#### Passo 8: Executar Tunnel

**Opção A: Execução Manual (Para Testes)**
```bash
cloudflared tunnel run telegram-bot
```

Mantenha este terminal aberto.

**Opção B: Como Serviço Windows (Para Produção)**

```powershell
# Instalar como serviço
cloudflared service install

# Iniciar serviço
Start-Service cloudflared

# Verificar status
Get-Service cloudflared

# Configurar auto-start
Set-Service cloudflared -StartupType Automatic
```

**Obter URL do Tunnel:**

Se não tem domínio, ao executar o tunnel você verá uma URL como:
```
https://telegram-bot-xxxxx.trycloudflare.com
```

Use esta URL no Asaas.

---

## Opção 2: ngrok (Alternativa Rápida)

### ✅ Vantagens

- Muito rápido de configurar
- Não precisa de conta
- Funciona imediatamente

### ⚠️ Limitações

- URL muda a cada reinício (versão gratuita)
- Limites na versão gratuita
- Não recomendado para produção

### 📖 Instalação e Uso

**Windows:**
```bash
# Via Chocolatey
choco install ngrok

# OU baixe de: https://ngrok.com/download
```

**Uso:**
```bash
# 1. Execute o bot
python main.py

# 2. Em outro terminal, execute ngrok
ngrok http 5000
```

**Resultado:** Você verá algo como:
```
Forwarding  https://abc123def456.ngrok.io -> http://localhost:5000
```

**Use no Asaas:** `https://abc123def456.ngrok.io/webhook/asaas`

⚠️ **Atenção:** A URL muda toda vez que você reinicia o ngrok.

---

## Opção 3: Produção com Domínio Próprio

### 🎯 Quando usar?

- Bot em produção com usuários reais
- Precisa de URL fixa e profissional
- Quer máximo controle

### 📋 Requisitos

- Servidor VPS (DigitalOcean, AWS EC2, Linode, etc.) OU
- Serviço Cloud (Railway, Render, Heroku, etc.) OU
- Servidor próprio com IP público
- Domínio próprio (ou subdomínio)
- SSL/HTTPS (Let's Encrypt gratuito)

---

### Sub-opção A: Servidor VPS (Mais Controle)

#### 1. Configurar Servidor

```bash
# Instalar Nginx
sudo apt update
sudo apt install nginx

# Instalar Certbot (SSL)
sudo apt install certbot python3-certbot-nginx
```

#### 2. Configurar Nginx

Crie `/etc/nginx/sites-available/telegram-bot`:

```nginx
server {
    listen 80;
    server_name bot.seudominio.com;
    
    location / {
        proxy_pass http://localhost:5000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

#### 3. Ativar Configuração

```bash
sudo ln -s /etc/nginx/sites-available/telegram-bot /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl reload nginx
```

#### 4. Configurar SSL (HTTPS)

```bash
sudo certbot --nginx -d bot.seudominio.com
```

Isso configurará HTTPS automaticamente.

#### 5. Configurar Bot como Serviço

Crie `/etc/systemd/system/telegram-bot.service`:

```ini
[Unit]
Description=Telegram Bot com Asaas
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

---

### Sub-opção B: Plataformas Cloud (Mais Simples)

#### Railway (Recomendado - Grátis para começar)

1. Acesse [railway.app](https://railway.app)
2. Conecte seu repositório GitHub
3. Railway fornece URL automática: `seu-projeto.railway.app`
4. Configure variáveis de ambiente no painel
5. Deploy automático

**URL:** `https://seu-projeto.railway.app/webhook/asaas`

#### Render

1. Acesse [render.com](https://render.com)
2. Crie novo Web Service
3. Conecte repositório
4. Render fornece URL: `seu-projeto.onrender.com`

**URL:** `https://seu-projeto.onrender.com/webhook/asaas`

#### Heroku

1. Acesse [heroku.com](https://heroku.com)
2. Crie novo app
3. Heroku fornece URL: `seu-projeto.herokuapp.com`

**URL:** `https://seu-projeto.herokuapp.com/webhook/asaas`

---

## Configuração no Asaas

### Passo 1: Acessar Painel

1. Acesse o painel do Asaas
2. Vá em **Integrações** → **Webhooks**
3. Clique em **Adicionar Webhook**

### Passo 2: Configurar URL

**URL do endpoint:** `https://sua-url.com/webhook/asaas`

Exemplos:
- Cloudflare: `https://bot.seudominio.com/webhook/asaas`
- ngrok: `https://abc123.ngrok.io/webhook/asaas`
- Railway: `https://seu-projeto.railway.app/webhook/asaas`

⚠️ **Importante:**
- Use **HTTPS** (não HTTP)
- Sem barra no final
- Rota completa: `/webhook/asaas`

### Passo 3: Selecionar Eventos

Selecione todos os eventos necessários:

- ✅ **PAYMENT_CONFIRMED** - Pagamento confirmado
- ✅ **PAYMENT_RECEIVED** - Pagamento recebido
- ✅ **PAYMENT_OVERDUE** - Pagamento em atraso
- ✅ **PAYMENT_DELETED** - Pagamento deletado
- ✅ **SUBSCRIPTION_CREATED** - Assinatura criada
- ✅ **SUBSCRIPTION_UPDATED** - Assinatura atualizada
- ✅ **SUBSCRIPTION_DELETED** - Assinatura deletada

### Passo 4: Token de Segurança (Opcional)

Para maior segurança, configure um token:

1. No painel do Asaas, gere um token
2. No arquivo `.env`, adicione:
   ```bash
   ASAAS_WEBHOOK_TOKEN=seu_token_aqui
   ```

### Passo 5: Salvar

Clique em **Salvar** e o webhook estará ativo.

---

## Configuração no Bot

### Arquivo .env

Edite o arquivo `.env`:

```bash
# URL do webhook (use a URL que você configurou)
WEBHOOK_URL=https://bot.seudominio.com
# OU
WEBHOOK_URL=https://abc123.ngrok.io
# OU
WEBHOOK_URL=https://seu-projeto.railway.app

# Porta do Flask (padrão 5000)
WEBHOOK_PORT=5000

# Token do webhook (se configurado no Asaas)
ASAAS_WEBHOOK_TOKEN=seu_token_opcional
```

### Executar Bot

```bash
python main.py
```

O bot estará escutando na porta 5000 para receber webhooks.

---

## Testes e Validação

### Teste 1: Verificar se o Bot está Acessível

```bash
# Teste local
curl http://localhost:5000/health

# Teste público (use sua URL)
curl https://bot.seudominio.com/health
```

**Resultado esperado:** `{"status": "ok"}`

### Teste 2: Verificar Webhook no Asaas

1. No painel do Asaas, vá em **Webhooks**
2. Clique no webhook criado
3. Veja o **Histórico** de tentativas
4. Verifique se há erros (404, 500, etc.)

### Teste 3: Testar Webhook Manualmente

```bash
curl -X POST https://bot.seudominio.com/webhook/asaas \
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

### Teste 4: Verificar Logs do Bot

No terminal onde o bot está rodando, você deve ver:
```
Webhook do Asaas recebido
```

### Teste 5: Pagamento de Teste

1. No painel do Asaas, crie um pagamento de teste
2. Verifique se o webhook foi recebido
3. Verifique se o bot processou corretamente

---

## Troubleshooting

### ❌ Problema: "Webhook não está sendo recebido"

**Soluções:**

1. **Verificar se o bot está rodando:**
   ```bash
   python main.py
   ```

2. **Verificar se a porta está acessível:**
   ```bash
   curl http://localhost:5000/health
   ```

3. **Verificar URL no Asaas:**
   - Deve ser exatamente: `https://sua-url.com/webhook/asaas`
   - Deve usar HTTPS (não HTTP)
   - Sem barra no final

4. **Verificar firewall:**
   - Porta 5000 deve estar aberta
   - Se usar Nginx, portas 80/443 devem estar abertas

5. **Verificar logs do Asaas:**
   - Painel Asaas → Webhooks → Histórico
   - Veja se há erros (404, 500, timeout, etc.)

---

### ❌ Problema: "Erro 404 Not Found"

**Soluções:**

1. Verifique se a rota está correta: `/webhook/asaas`
2. Verifique se o Flask está rodando na porta 5000
3. Verifique se o Nginx está redirecionando corretamente
4. Teste localmente primeiro: `curl http://localhost:5000/webhook/asaas`

---

### ❌ Problema: "Erro SSL/HTTPS"

**Soluções:**

1. Certifique-se de usar HTTPS na URL do webhook
2. Se usar ngrok/Cloudflare, a URL já vem com HTTPS
3. Se usar servidor próprio, configure SSL com Let's Encrypt:
   ```bash
   sudo certbot --nginx -d bot.seudominio.com
   ```

---

### ❌ Problema: "Tunnel não conecta" (Cloudflare)

**Soluções:**

1. Verifique se o bot está rodando: `python main.py`
2. Verifique se a porta 5000 está acessível: `curl http://localhost:5000/health`
3. Verifique os logs do tunnel para erros
4. Verifique o arquivo `config.yml` está correto
5. Tente recriar o tunnel:
   ```bash
   cloudflared tunnel delete telegram-bot
   cloudflared tunnel create telegram-bot
   ```

---

### ❌ Problema: "URL não funciona"

**Soluções:**

1. Verifique se o tunnel está rodando: `cloudflared tunnel list`
2. Verifique o arquivo `config.yml` está correto
3. Teste a URL diretamente no navegador: `https://bot.seudominio.com/health`
4. Verifique DNS (se usar domínio próprio): `nslookup bot.seudominio.com`

---

### ❌ Problema: "Serviço não inicia" (Windows)

**Soluções:**

```powershell
# Verificar status
Get-Service cloudflared

# Reiniciar serviço
Restart-Service cloudflared

# Ver logs
Get-EventLog -LogName Application -Source cloudflared -Newest 10

# Reinstalar serviço
cloudflared service uninstall
cloudflared service install
```

---

## Comparação de Opções

| Recurso | Cloudflare Tunnel | ngrok | VPS/Cloud |
|---------|------------------|-------|-----------|
| **URL Fixa** | ✅ Sim | ❌ Não (free) | ✅ Sim |
| **Gratuito** | ✅ Sim | ✅ Sim (limitado) | ⚠️ Depende |
| **HTTPS** | ✅ Automático | ✅ Automático | ⚠️ Precisa configurar |
| **Estabilidade** | ✅ Muito estável | ⚠️ Pode cair | ✅ Muito estável |
| **Limites** | ✅ Sem limites | ⚠️ Limites no free | ✅ Sem limites |
| **Produção** | ✅ Recomendado | ❌ Não recomendado | ✅ Recomendado |
| **Complexidade** | ⭐⭐ Média | ⭐ Muito fácil | ⭐⭐⭐ Alta |
| **Custo** | 💰 Grátis | 💰 Grátis | 💰 VPS: ~$5/mês |

---

## Resumo Rápido por Cenário

### 🧪 Para Testes Rápidos

```bash
# Opção mais rápida: ngrok
ngrok http 5000
# Use a URL gerada no Asaas
```

### 🚀 Para Testes com URL Fixa

```bash
# Cloudflare Tunnel rápido
cloudflared tunnel --url http://localhost:5000
# Use a URL gerada no Asaas
```

### 🏭 Para Produção Local

```bash
# Cloudflare Tunnel nomeado + serviço Windows
cloudflared tunnel create telegram-bot
# Configure config.yml
cloudflared service install
# Use URL fixa no Asaas
```

### 🌐 Para Produção Profissional

```bash
# Servidor VPS + Nginx + SSL
# OU
# Railway/Render/Heroku
# Use domínio próprio no Asaas
```

---

## Checklist Final

Antes de considerar tudo configurado, verifique:

- [ ] Bot está rodando: `python main.py`
- [ ] URL está acessível: `curl https://sua-url.com/health`
- [ ] Webhook configurado no Asaas com URL correta
- [ ] Eventos selecionados no Asaas
- [ ] `.env` configurado com `WEBHOOK_URL`
- [ ] Teste manual do webhook funcionou
- [ ] Logs do bot mostram recebimento de webhooks
- [ ] Pagamento de teste processado corretamente

---

## Comandos Úteis

### Cloudflare Tunnel

```bash
# Criar tunnel
cloudflared tunnel create telegram-bot

# Listar tunnels
cloudflared tunnel list

# Executar tunnel
cloudflared tunnel run telegram-bot

# Ver informações
cloudflared tunnel info telegram-bot

# Deletar tunnel
cloudflared tunnel delete telegram-bot

# Configurar DNS
cloudflared tunnel route dns telegram-bot bot.seudominio.com
```

### ngrok

```bash
# Iniciar
ngrok http 5000

# Ver dashboard
# Acesse: http://localhost:4040
```

### Testes

```bash
# Testar health
curl https://sua-url.com/health

# Testar webhook
curl -X POST https://sua-url.com/webhook/asaas \
  -H "Content-Type: application/json" \
  -d '{"event":"PAYMENT_CONFIRMED","payment":{"id":"test"}}'
```

---

## Próximos Passos

1. ✅ Escolha uma opção (recomendado: Cloudflare Tunnel)
2. ✅ Configure o domínio/tunnel
3. ✅ Configure webhook no Asaas
4. ✅ Configure `.env` do bot
5. ✅ Teste tudo
6. ✅ Monitore logs
7. ✅ Coloque em produção!

---

**Dúvidas?** Verifique os logs do bot e do tunnel para identificar problemas específicos.

**Suporte:** Consulte a documentação oficial:
- [Cloudflare Tunnel](https://developers.cloudflare.com/cloudflare-one/connections/connect-apps/)
- [Asaas Webhooks](https://asaas.com/desenvolvedores)

