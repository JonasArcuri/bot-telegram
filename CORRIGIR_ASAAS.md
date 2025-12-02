# Como Corrigir o Erro do Asaas

## ❌ Erro Atual

```
invalid_environment: A chave de API informada não pertence a este ambiente
```

## 🔍 Causa do Problema

Você tem:
- **Chave de API de PRODUÇÃO**: `$aact_prod_...` 
- **Configurado para SANDBOX**: `ASAAS_SANDBOX=true`

Isso causa conflito! A chave de produção não funciona no ambiente de sandbox.

---

## ✅ Solução

### Opção 1: Usar Produção (Recomendado se já tem chave de produção)

**Edite o arquivo `.env`:**

```bash
ASAAS_SANDBOX=false
```

**Pronto!** Agora o bot usará a API de produção do Asaas.

---

### Opção 2: Usar Sandbox (Para Testes)

Se você quer testar primeiro, precisa de uma chave de API de **sandbox**:

1. **Acesse o painel do Asaas**
2. **Vá em Integrações → API**
3. **Gere uma nova chave de API no ambiente SANDBOX**
4. **Copie a chave** (ela começará com `$aact_YTU...` ou similar)
5. **Atualize no `.env`:**

```bash
ASAAS_API_KEY=$aact_YTU_sua_chave_sandbox_aqui
ASAAS_SANDBOX=true
```

---

## 📋 Como Identificar o Tipo de Chave

| Tipo | Prefixo | Ambiente |
|------|---------|----------|
| **Produção** | `$aact_prod_` | Produção real |
| **Sandbox** | `$aact_YTU_` ou similar | Testes |

---

## 🔧 Verificar Configuração Atual

Execute para verificar:

```bash
python -c "from dotenv import load_dotenv; import os; load_dotenv(); print(f'SANDBOX: {os.getenv(\"ASAAS_SANDBOX\")}'); print(f'API Key: {os.getenv(\"ASAAS_API_KEY\")[:20]}...')"
```

---

## ✅ Depois de Corrigir

1. **Reinicie o bot:**
   ```bash
   python main.py
   ```

2. **Teste novamente:**
   - Envie `/start` no Telegram
   - Clique em um plano
   - Deve funcionar sem erros!

---

## 💡 Dica

- **Para desenvolvimento/testes**: Use `ASAAS_SANDBOX=true` com chave de sandbox
- **Para produção**: Use `ASAAS_SANDBOX=false` com chave de produção

---

**Problema resolvido!** 🎉

