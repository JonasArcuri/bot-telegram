# Tutorial Completo: Cloudflare Tunnel para Webhooks

## ⚡ Início Rápido (5 minutos)

Se você quer começar rapidamente sem domínio próprio:

```bash
# 1. Instalar
choco install cloudflared

# 2. Autenticar (abre navegador)
cloudflared tunnel login

# 3. Criar tunnel rápido
cloudflared tunnel --url http://localhost:5000
```

Copie a URL gerada (ex: `https://abc123.trycloudflare.com`) e use no Asaas: `https://abc123.trycloudflare.com/webhook/asaas`

**Pronto!** ✅

---

## 📖 Tutorial Completo

## Por que Cloudflare Tunnel?

✅ **URL fixa** - Não muda como o ngrok  
✅ **Gratuito** - Sem limites de uso  
✅ **HTTPS automático** - SSL incluso  
✅ **Mais estável** - Melhor para produção  
✅ **Sem instalação de servidor** - Funciona localmente  

## Pré-requisitos

- Conta no Cloudflare (gratuita)
- Domínio próprio (ou use um subdomínio do Cloudflare)
- Bot rodando localmente na porta 5000

## Passo 1: Criar Conta no Cloudflare

1. Acesse [dash.cloudflare.com/sign-up](https://dash.cloudflare.com/sign-up)
2. Crie uma conta gratuita
3. Faça login no painel

## Passo 2: Adicionar Domínio ao Cloudflare

### Opção A: Usar seu próprio domínio

1. No painel do Cloudflare, clique em **"Add a Site"**
2. Digite seu domínio (ex: `meudominio.com`)
3. Escolha o plano **Free**
4. Cloudflare vai mostrar os nameservers
5. Vá no seu registrador de domínio e altere os nameservers para os fornecidos pelo Cloudflare
6. Aguarde a propagação (pode levar algumas horas)

### Opção B: Usar subdomínio do Cloudflare (Mais Rápido)

Se você não tem um domínio próprio, pode usar um subdomínio do Cloudflare:

1. No painel, vá em **Zero Trust** → **Access** → **Tunnels**
2. Você pode usar um subdomínio temporário ou configurar um domínio próprio depois

**Nota**: Para produção, recomendo ter um domínio próprio. Mas para testes, podemos usar o método direto do tunnel.

## Passo 3: Instalar Cloudflared

### Windows

**Opção 1: Via Chocolatey (Recomendado)**
```powershell
# Se não tem Chocolatey, instale primeiro:
# Abra PowerShell como Administrador e execute:
Set-ExecutionPolicy Bypass -Scope Process -Force; [System.Net.ServicePointManager]::SecurityProtocol = [System.Net.ServicePointManager]::SecurityProtocol -bor 3072; iex ((New-Object System.Net.WebClient).DownloadString('https://community.chocolatey.org/install.ps1'))

# Depois instale cloudflared:
choco install cloudflared
```

**Opção 2: Download Manual**
1. Acesse: https://github.com/cloudflare/cloudflared/releases
2. Baixe `cloudflared-windows-amd64.exe`
3. Renomeie para `cloudflared.exe`
4. Coloque em uma pasta (ex: `C:\cloudflared\`)
5. Adicione a pasta ao PATH do Windows

**Opção 3: Via Scoop**
```powershell
scoop install cloudflared
```

### Verificar Instalação

Abra um novo terminal/PowerShell e execute:
```bash
cloudflared --version
```

Deve mostrar a versão instalada.

## Passo 4: Autenticar no Cloudflare

1. Abra o terminal/PowerShell
2. Execute:
```bash
cloudflared tunnel login
```

3. Isso abrirá seu navegador
4. Selecione o domínio que você adicionou ao Cloudflare
5. Autorize o acesso
6. Um arquivo de certificado será salvo em: `C:\Users\SeuUsuario\.cloudflared\cert.pem`

## Passo 5: Criar o Tunnel

### Método 1: Tunnel Rápido (Mais Simples - Para Testes)

Este método cria um tunnel temporário sem precisar configurar domínio:

```bash
cloudflared tunnel --url http://localhost:5000
```

**O que acontece:**
- Cloudflare gera uma URL aleatória (ex: `https://random-name.trycloudflare.com`)
- Esta URL fica ativa enquanto o comando estiver rodando
- **Limitação**: A URL muda a cada execução

**Para usar:**
1. Copie a URL gerada (ex: `https://abc123.trycloudflare.com`)
2. Configure no Asaas: `https://abc123.trycloudflare.com/webhook/asaas`
3. Configure no `.env`: `WEBHOOK_URL=https://abc123.trycloudflare.com`

### Método 2: Tunnel Nomeado (Recomendado - URL Fixa)

Este método cria um tunnel permanente com URL fixa:

#### 5.1. Criar o Tunnel

```bash
cloudflared tunnel create telegram-bot
```

Isso criará um tunnel chamado "telegram-bot" e mostrará o ID do tunnel (guarde esse ID).

#### 5.2. Configurar o Tunnel

Crie um arquivo de configuração em: `C:\Users\SeuUsuario\.cloudflared\config.yml`

**Conteúdo do arquivo:**
```yaml
tunnel: telegram-bot  # Nome do tunnel criado
credentials-file: C:\Users\SeuUsuario\.cloudflared\<TUNNEL_ID>.json

ingress:
  # Rota para webhooks do Asaas
  - hostname: bot.seudominio.com  # OU use trycloudflare.com para testes
    service: http://localhost:5000
  
  # Rota catch-all (deve ser a última)
  - service: http_status:404
```

**Se você NÃO tem domínio próprio**, use:
```yaml
tunnel: telegram-bot
credentials-file: C:\Users\SeuUsuario\.cloudflared\<TUNNEL_ID>.json

ingress:
  - service: http://localhost:5000
```

#### 5.3. Obter URL do Tunnel (Sem Domínio Próprio)

Se você não tem domínio próprio, o Cloudflare pode gerar uma URL:

```bash
cloudflared tunnel route dns telegram-bot bot.seudominio.com
```

**OU**, para usar o domínio temporário do Cloudflare:

1. Execute o tunnel:
```bash
cloudflared tunnel run telegram-bot
```

2. O Cloudflare mostrará uma URL como: `https://telegram-bot-xxxxx.trycloudflare.com`
3. Use essa URL no Asaas

#### 5.4. Configurar DNS (Se tiver domínio próprio)

Se você tem um domínio no Cloudflare:

```bash
cloudflared tunnel route dns telegram-bot bot.seudominio.com
```

Isso criará automaticamente um registro DNS apontando `bot.seudominio.com` para o tunnel.

## Passo 6: Executar o Tunnel

### Opção A: Execução Manual (Para Testes)

Abra um terminal e execute:
```bash
cloudflared tunnel run telegram-bot
```

Mantenha este terminal aberto enquanto o bot estiver rodando.

### Opção B: Executar como Serviço Windows (Recomendado para Produção)

#### 6.1. Instalar como Serviço

```bash
cloudflared service install
```

#### 6.2. Iniciar o Serviço

```powershell
# Como Administrador
Start-Service cloudflared
```

#### 6.3. Verificar Status

```powershell
Get-Service cloudflared
```

#### 6.4. Configurar para Iniciar Automaticamente

O serviço já inicia automaticamente, mas você pode verificar:

```powershell
Set-Service cloudflared -StartupType Automatic
```

## Passo 7: Configurar no Bot

### 7.1. Arquivo .env

Edite o arquivo `.env`:

```bash
# Use a URL do seu tunnel
WEBHOOK_URL=https://bot.seudominio.com
# OU se usar trycloudflare.com:
WEBHOOK_URL=https://telegram-bot-xxxxx.trycloudflare.com

# Porta do Flask (padrão 5000)
WEBHOOK_PORT=5000
```

### 7.2. Testar Localmente

1. Execute o bot:
```bash
python main.py
```

2. Em outro terminal, teste se está acessível:
```bash
curl https://bot.seudominio.com/health
# OU
curl https://telegram-bot-xxxxx.trycloudflare.com/health
```

Deve retornar: `{"status": "ok"}`

## Passo 8: Configurar no Asaas

1. Acesse o painel do Asaas
2. Vá em **Integrações** → **Webhooks**
3. Clique em **Adicionar Webhook**
4. **URL do endpoint**: `https://bot.seudominio.com/webhook/asaas`
   - OU: `https://telegram-bot-xxxxx.trycloudflare.com/webhook/asaas`
5. **Eventos** (selecione todos):
   - ✅ PAYMENT_CONFIRMED
   - ✅ PAYMENT_RECEIVED
   - ✅ PAYMENT_OVERDUE
   - ✅ PAYMENT_DELETED
   - ✅ SUBSCRIPTION_CREATED
   - ✅ SUBSCRIPTION_UPDATED
   - ✅ SUBSCRIPTION_DELETED
6. Clique em **Salvar**

## Passo 9: Testar o Webhook

### Método 1: Via Painel Asaas

Após criar o webhook, o Asaas pode enviar um evento de teste. Verifique os logs do bot.

### Método 2: Via cURL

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

### Método 3: Verificar Logs

No terminal onde o bot está rodando, você deve ver:
```
Webhook do Asaas recebido
```

## Configuração Completa - Resumo

### Arquivos Necessários

1. **Config do Tunnel**: `C:\Users\SeuUsuario\.cloudflared\config.yml`
```yaml
tunnel: telegram-bot
credentials-file: C:\Users\SeuUsuario\.cloudflared\<TUNNEL_ID>.json

ingress:
  - service: http://localhost:5000
```

2. **Arquivo .env**:
```bash
WEBHOOK_URL=https://bot.seudominio.com
WEBHOOK_PORT=5000
```

### Comandos Úteis

```bash
# Criar tunnel
cloudflared tunnel create telegram-bot

# Listar tunnels
cloudflared tunnel list

# Executar tunnel
cloudflared tunnel run telegram-bot

# Ver logs do tunnel
cloudflared tunnel info telegram-bot

# Deletar tunnel (se necessário)
cloudflared tunnel delete telegram-bot
```

## Troubleshooting

### Problema: "Tunnel não conecta"

**Solução:**
1. Verifique se o bot está rodando: `python main.py`
2. Verifique se a porta 5000 está acessível: `curl http://localhost:5000/health`
3. Verifique os logs do tunnel para erros

### Problema: "URL não funciona"

**Solução:**
1. Verifique se o tunnel está rodando: `cloudflared tunnel list`
2. Verifique o arquivo `config.yml` está correto
3. Teste a URL diretamente no navegador: `https://bot.seudominio.com/health`

### Problema: "Webhook não chega"

**Solução:**
1. Verifique a URL no Asaas está correta: `https://bot.seudominio.com/webhook/asaas`
2. Verifique se está usando HTTPS (não HTTP)
3. Verifique os logs do Asaas (painel → Webhooks → Histórico)
4. Teste manualmente com cURL

### Problema: "Serviço não inicia"

**Solução:**
```powershell
# Verificar status
Get-Service cloudflared

# Reiniciar serviço
Restart-Service cloudflared

# Ver logs do serviço
Get-EventLog -LogName Application -Source cloudflared -Newest 10
```

## Vantagens do Cloudflare Tunnel vs ngrok

| Recurso | Cloudflare Tunnel | ngrok |
|---------|------------------|-------|
| URL Fixa | ✅ Sim (com domínio) | ❌ Não (gratuito) |
| Gratuito | ✅ Sim | ✅ Sim (limitado) |
| HTTPS | ✅ Automático | ✅ Automático |
| Estabilidade | ✅ Muito estável | ⚠️ Pode cair |
| Limites | ✅ Sem limites | ⚠️ Limites no free |
| Produção | ✅ Recomendado | ⚠️ Não recomendado |

## Próximos Passos

1. ✅ Tunnel configurado e rodando
2. ✅ URL configurada no `.env`
3. ✅ Webhook configurado no Asaas
4. ✅ Testar com pagamento de teste
5. ✅ Monitorar logs para confirmar funcionamento

## Script de Automação (Opcional)

Crie um arquivo `start-tunnel.bat` para facilitar:

```batch
@echo off
echo Iniciando Cloudflare Tunnel...
start "Cloudflare Tunnel" cmd /k "cloudflared tunnel run telegram-bot"
timeout /t 3
echo Iniciando Bot Telegram...
python main.py
```

Execute: `start-tunnel.bat`

---

**Dúvidas?** Verifique os logs do tunnel e do bot para identificar problemas específicos.

