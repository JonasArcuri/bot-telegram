# Guia: Pagamento Pix no Telegram

## 🎉 Funcionalidade Implementada

Agora o bot gera **QR Code Pix diretamente no Telegram**! O usuário não precisa sair do app para pagar.

---

## 📋 Como Funciona

### Fluxo Completo:

1. **Usuário envia `/start`** → Bot verifica assinatura
2. **Sem assinatura** → Bot mostra botões de planos (Mensal/Anual)
3. **Usuário clica em um plano** → Bot cria cobrança Pix no Asaas
4. **Bot gera QR Code** → Envia imagem do QR Code no Telegram
5. **Usuário paga** → Escaneia QR Code ou copia código Pix
6. **Bot verifica pagamento** → A cada 30 segundos verifica se foi pago
7. **Pagamento confirmado** → Bot cria assinatura e envia link do grupo

---

## 🔧 Arquivos Criados/Modificados

### Novos Arquivos:

1. **`pix_service.py`** - Serviço para criar pagamentos Pix e gerar QR Codes
2. **`payment_checker.py`** - Sistema de verificação periódica de pagamentos
3. **`GUIA_PIX.md`** - Este guia

### Arquivos Modificados:

1. **`bot_handlers.py`** - Agora envia QR Code ao invés de link externo
2. **`main.py`** - Adicionado verificador de pagamentos
3. **`requirements.txt`** - Adicionado `qrcode[pil]` e `Pillow`
4. **`webhook_handler.py`** - Atualizado para processar pagamentos Pix

---

## ✅ Funcionalidades

### 1. Geração de QR Code

- ✅ Cria cobrança Pix no Asaas
- ✅ Obtém código Pix (Copia e Cola)
- ✅ Gera QR Code a partir do código
- ✅ Envia imagem no Telegram

### 2. Botão "Copiar Código Pix"

- ✅ Botão inline na mensagem do QR Code
- ✅ Ao clicar, envia código Pix formatado
- ✅ Usuário pode copiar e colar no app do banco

### 3. Verificação Automática

- ✅ Verifica pagamentos a cada 30 segundos
- ✅ Quando confirmado, cria assinatura automaticamente
- ✅ Notifica usuário e envia link do grupo

### 4. Integração com Webhooks

- ✅ Webhooks do Asaas também processam pagamentos Pix
- ✅ Redundância para garantir confirmação rápida

---

## 🧪 Como Testar

### Teste 1: Gerar QR Code

1. Envie `/start` para o bot
2. Clique em "📅 Plano Mensal" ou "📆 Plano Anual"
3. **Resultado esperado:**
   - Bot envia imagem do QR Code
   - Mensagem com valor e vencimento
   - Botão "📋 Copiar Código Pix"

### Teste 2: Copiar Código Pix

1. Clique no botão "📋 Copiar Código Pix"
2. **Resultado esperado:**
   - Bot envia código Pix formatado
   - Código pode ser copiado

### Teste 3: Verificação de Pagamento

1. Realize um pagamento Pix de teste no Asaas
2. Aguarde até 30 segundos
3. **Resultado esperado:**
   - Bot detecta pagamento
   - Cria assinatura automaticamente
   - Envia mensagem de confirmação
   - Envia link do grupo privado

---

## ⚙️ Configuração

### Variáveis Necessárias

No arquivo `.env`:

```bash
# Asaas (já configurado)
ASAAS_API_KEY=$aact_prod_...
ASAAS_SANDBOX=false  # false para produção
ASAAS_PRICE_MONTHLY=19.90
ASAAS_PRICE_YEARLY=119.90
```

### Dependências

Já instaladas automaticamente:
- `qrcode[pil]` - Geração de QR Codes
- `Pillow` - Processamento de imagens

---

## 🔍 Troubleshooting

### QR Code não aparece

**Solução:**
1. Verifique se `qrcode` e `Pillow` estão instalados:
   ```bash
   pip install qrcode[pil] Pillow
   ```
2. Verifique logs para erros ao criar pagamento Pix
3. Verifique se a API do Asaas está retornando `pixCopiaECola`

### Pagamento não é detectado

**Soluções:**
1. Verifique se o verificador está rodando (logs devem mostrar "Verificador de pagamentos Pix configurado")
2. Verifique se o webhook do Asaas está configurado
3. Verifique logs para erros na verificação

### Código Pix não aparece

**Solução:**
1. Verifique se o Asaas está retornando `pixCopiaECola` na resposta
2. Verifique se o pagamento foi criado corretamente
3. Verifique logs para erros

---

## 📊 Fluxo Detalhado

```
Usuário → /start
    ↓
Bot verifica assinatura
    ↓
Sem assinatura → Mostra botões
    ↓
Usuário clica em plano
    ↓
Bot cria pagamento Pix no Asaas
    ↓
Bot obtém código Pix
    ↓
Bot gera QR Code
    ↓
Bot envia QR Code no Telegram
    ↓
Usuário paga via Pix
    ↓
[Verificador a cada 30s OU Webhook]
    ↓
Pagamento confirmado
    ↓
Bot cria assinatura
    ↓
Bot notifica usuário
    ↓
Bot envia link do grupo
```

---

## 🎯 Vantagens

✅ **Experiência melhor** - Usuário não sai do Telegram  
✅ **Mais rápido** - Pagamento instantâneo via Pix  
✅ **Automático** - Verificação e criação de assinatura automática  
✅ **Confiável** - Dupla verificação (polling + webhook)  

---

## 📝 Notas Importantes

1. **Vencimento:** Pagamentos Pix têm 3 dias de validade (configurável)
2. **Verificação:** O bot verifica a cada 30 segundos (configurável)
3. **Webhooks:** Também processam pagamentos para resposta mais rápida
4. **Assinatura:** Após pagamento, cria assinatura recorrente automaticamente

---

**Pronto para usar!** 🚀

Teste enviando `/start` e escolhendo um plano. O QR Code será gerado automaticamente!

