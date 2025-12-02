# Bancos de Dados Gratuitos para o Bot

## 🎯 Recomendações por Cenário

### 🥇 **Opção 1: SQLite (Já está configurado)** ⭐ MAIS SIMPLES

**Vantagens:**
- ✅ Já está funcionando no projeto
- ✅ Zero configuração
- ✅ Arquivo local (sem servidor)
- ✅ Perfeito para começar
- ✅ Gratuito e ilimitado

**Limitações:**
- ⚠️ Apenas local (não acessível remotamente)
- ⚠️ Não ideal para múltiplos servidores

**Uso atual:**
```bash
DATABASE_URL=sqlite:///bot.db
```

**Quando usar:** Desenvolvimento, testes, ou produção simples com um único servidor.

---

### 🥈 **Opção 2: PostgreSQL (Supabase)** ⭐ RECOMENDADO PARA PRODUÇÃO

**Supabase** oferece PostgreSQL gratuito com:
- ✅ 500 MB de banco gratuito
- ✅ 2 GB de transferência/mês
- ✅ API REST automática
- ✅ Dashboard web
- ✅ Backups automáticos
- ✅ SSL incluso

**Como configurar:**

1. **Criar conta:**
   - Acesse [supabase.com](https://supabase.com)
   - Crie uma conta gratuita
   - Crie um novo projeto

2. **Obter string de conexão:**
   - No painel do Supabase, vá em **Settings** → **Database**
   - Copie a **Connection string** (URI)
   - Formato: `postgresql://postgres:[SENHA]@db.xxxxx.supabase.co:5432/postgres`

3. **Configurar no .env:**
   ```bash
   DATABASE_URL=postgresql://postgres:sua_senha@db.xxxxx.supabase.co:5432/postgres
   ```

4. **Atualizar requirements.txt:**
   ```bash
   # Adicionar driver PostgreSQL
   psycopg2-binary==2.9.9
   ```

**Limite gratuito:** 500 MB (suficiente para milhares de usuários)

**Quando usar:** Produção, quando precisa de banco na nuvem, múltiplos servidores.

---

### 🥉 **Opção 3: PostgreSQL (Neon)** ⭐ ALTERNATIVA

**Neon** oferece PostgreSQL serverless:
- ✅ 0.5 GB de banco gratuito
- ✅ Pausa automática quando não usado
- ✅ Branching (cria cópias do banco)
- ✅ SSL incluso

**Como configurar:**

1. Acesse [neon.tech](https://neon.tech)
2. Crie conta gratuita
3. Crie um projeto
4. Copie a connection string
5. Configure no `.env` similar ao Supabase

**Limite gratuito:** 0.5 GB

---

### 🏅 **Opção 4: MySQL (PlanetScale)** 

**PlanetScale** oferece MySQL serverless:
- ✅ 1 banco gratuito
- ✅ 1 GB de storage
- ✅ 1 bilhão de reads/mês
- ✅ Branching (cria cópias do banco)

**Como configurar:**

1. Acesse [planetscale.com](https://planetscale.com)
2. Crie conta gratuita
3. Crie um banco
4. Obtenha connection string
5. Configure no `.env`:
   ```bash
   DATABASE_URL=mysql://usuario:senha@host:3306/banco
   ```

**Limite gratuito:** 1 GB

---

### 🏅 **Opção 5: MongoDB (MongoDB Atlas)**

**MongoDB Atlas** oferece MongoDB na nuvem:
- ✅ 512 MB de storage gratuito
- ✅ Shared cluster gratuito
- ✅ SSL incluso

**Como configurar:**

1. Acesse [mongodb.com/cloud/atlas](https://www.mongodb.com/cloud/atlas)
2. Crie conta gratuita
3. Crie cluster (escolha FREE)
4. Obtenha connection string
5. Configure no `.env`:
   ```bash
   DATABASE_URL=mongodb+srv://usuario:senha@cluster.mongodb.net/banco
   ```

**Nota:** Seria necessário adaptar o código para usar MongoDB ao invés de SQLAlchemy.

**Limite gratuito:** 512 MB

---

## 📊 Comparação Rápida

| Banco | Tipo | Storage Grátis | Facilidade | Recomendado Para |
|-------|------|----------------|------------|------------------|
| **SQLite** | Arquivo | Ilimitado | ⭐⭐⭐⭐⭐ | Desenvolvimento/Testes |
| **Supabase** | PostgreSQL | 500 MB | ⭐⭐⭐⭐ | Produção (Recomendado) |
| **Neon** | PostgreSQL | 0.5 GB | ⭐⭐⭐⭐ | Produção |
| **PlanetScale** | MySQL | 1 GB | ⭐⭐⭐ | Produção (MySQL) |
| **MongoDB Atlas** | MongoDB | 512 MB | ⭐⭐⭐ | Se preferir NoSQL |

---

## 🚀 Migração do SQLite para PostgreSQL (Supabase)

### Passo 1: Instalar driver PostgreSQL

```bash
pip install psycopg2-binary
```

Ou adicione ao `requirements.txt`:
```bash
psycopg2-binary==2.9.9
```

### Passo 2: Criar conta no Supabase

1. Acesse [supabase.com](https://supabase.com)
2. Clique em **Start your project**
3. Faça login com GitHub (ou crie conta)
4. Clique em **New Project**
5. Preencha:
   - **Name**: telegram-bot
   - **Database Password**: (crie uma senha forte)
   - **Region**: Escolha mais próxima (ex: South America)
6. Aguarde criação (2-3 minutos)

### Passo 3: Obter Connection String

1. No painel do Supabase, vá em **Settings** (ícone de engrenagem)
2. Clique em **Database**
3. Role até **Connection string**
4. Selecione **URI**
5. Copie a string (ex: `postgresql://postgres.xxxxx:[SENHA]@aws-0-sa-east-1.pooler.supabase.com:6543/postgres`)

### Passo 4: Configurar no .env

```bash
# Substitua a linha DATABASE_URL
DATABASE_URL=postgresql://postgres.xxxxx:sua_senha@aws-0-sa-east-1.pooler.supabase.com:6543/postgres
```

**Importante:** Substitua `[SENHA]` pela senha que você criou no passo 2.

### Passo 5: Testar

```bash
python main.py
```

O SQLAlchemy criará as tabelas automaticamente no primeiro uso.

### Passo 6: (Opcional) Migrar dados do SQLite

Se você já tem dados no SQLite e quer migrar:

```python
# Script de migração (criar arquivo migrate.py)
from sqlalchemy import create_engine
import pandas as pd

# Conectar aos dois bancos
sqlite_engine = create_engine('sqlite:///bot.db')
postgres_engine = create_engine('postgresql://...')  # Sua string do Supabase

# Ler dados do SQLite
users = pd.read_sql('SELECT * FROM users', sqlite_engine)
subscriptions = pd.read_sql('SELECT * FROM subscriptions', sqlite_engine)

# Escrever no PostgreSQL
users.to_sql('users', postgres_engine, if_exists='append', index=False)
subscriptions.to_sql('subscriptions', postgres_engine, if_exists='append', index=False)

print("Migração concluída!")
```

---

## 💡 Recomendação Final

### Para Desenvolvimento/Testes:
**Use SQLite** (já está configurado) ✅

### Para Produção:
**Use Supabase (PostgreSQL)** ⭐
- Mais fácil de configurar
- Dashboard web útil
- 500 MB é suficiente para começar
- Pode escalar depois

---

## 🔧 Atualizar Código para PostgreSQL

O código atual já funciona com PostgreSQL! Apenas mude a `DATABASE_URL` no `.env`.

**Nenhuma alteração no código é necessária** porque estamos usando SQLAlchemy, que suporta múltiplos bancos.

---

## 📝 Exemplo de .env com Supabase

```bash
# Telegram Bot
TELEGRAM_BOT_TOKEN=seu_token
TELEGRAM_GROUP_ID=seu_group_id
TELEGRAM_GROUP_LINK=https://t.me/joinchat/xxxxx

# Asaas
ASAAS_API_KEY=$aact_xxxxx
ASAAS_WEBHOOK_TOKEN=token_opcional
ASAAS_SANDBOX=false
ASAAS_PRICE_MONTHLY=19.90
ASAAS_PRICE_YEARLY=119.90

# Database - Supabase PostgreSQL
DATABASE_URL=postgresql://postgres.xxxxx:sua_senha@aws-0-sa-east-1.pooler.supabase.com:6543/postgres

# Server
WEBHOOK_URL=https://seu-dominio.com
WEBHOOK_PORT=5000

# Configurações
GRACE_PERIOD_DAYS=3
```

---

## 🆘 Troubleshooting

### Erro: "psycopg2 not found"

**Solução:**
```bash
pip install psycopg2-binary
```

### Erro: "Connection refused"

**Solução:**
- Verifique se a connection string está correta
- Verifique se o IP está liberado no Supabase (Settings → Database → Connection pooling)

### Erro: "SSL required"

**Solução:**
- Supabase requer SSL. Use a connection string com `?sslmode=require` se necessário
- Ou adicione ao final da URL: `?sslmode=require`

---

## 📚 Links Úteis

- [Supabase](https://supabase.com) - PostgreSQL gratuito
- [Neon](https://neon.tech) - PostgreSQL serverless
- [PlanetScale](https://planetscale.com) - MySQL serverless
- [MongoDB Atlas](https://www.mongodb.com/cloud/atlas) - MongoDB na nuvem

---

**Recomendação:** Comece com **SQLite** para desenvolvimento e migre para **Supabase** quando for para produção! 🚀

