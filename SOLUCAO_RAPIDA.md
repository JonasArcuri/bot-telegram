# 🚀 Solução Rápida - Erro de Conexão Supabase

## ❌ Problema Atual

O erro `could not translate host name` geralmente significa que o **banco está pausado** no Supabase.

## ✅ Solução Imediata

### Opção 1: Verificar se o banco está ativo (RECOMENDADO)

1. **Acesse:** https://supabase.com/dashboard
2. **Faça login** na sua conta
3. **Selecione o projeto:** `btxshcbjiuvpoiotccin`
4. **Verifique o status:**
   - Se aparecer botão **"Resume"** ou **"Restore"** → Clique nele
   - Aguarde 1-2 minutos para o banco inicializar
   - Tente conectar novamente

### Opção 2: Usar SQLite temporariamente (ENQUANTO RESOLVE)

Se você precisa testar o bot AGORA, use SQLite:

1. **Edite o `.env`:**
   ```bash
   DATABASE_URL=sqlite:///bot.db
   ```

2. **Teste:**
   ```bash
   python main.py
   ```

3. **Depois que o Supabase estiver ativo, volte para:**
   ```bash
   DATABASE_URL=postgresql://postgres:jonasarcuri123@db.btxshcbjiuvpoiotccin.supabase.co:5432/postgres
   ```

## 🔍 Como Verificar se o Banco Está Ativo

No painel do Supabase:
- ✅ **Ativo:** Você vê o dashboard normalmente
- ❌ **Pausado:** Aparece mensagem "Project paused" ou botão "Resume"

## 📝 URL Configurada Atualmente

```
postgresql://postgres:jonasarcuri123@db.btxshcbjiuvpoiotccin.supabase.co:5432/postgres
```

Esta URL está **correta**. O problema é que o banco precisa estar **ativo** para funcionar.

## 💡 Dica

**Para desenvolvimento/testes:** Use SQLite (mais simples)
**Para produção:** Use Supabase (mais robusto)

Você pode alternar entre os dois apenas mudando a `DATABASE_URL` no `.env`!

