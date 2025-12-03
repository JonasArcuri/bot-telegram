# 🚀 Configurar Banco Neon (PostgreSQL)

## 📋 Passo a Passo

### 1. Criar Conta no Neon

1. Acesse: https://neon.tech
2. Clique em **"Sign Up"** ou **"Get Started"**
3. Faça login com GitHub (recomendado) ou email
4. Crie uma conta gratuita

### 2. Criar Projeto

1. No dashboard, clique em **"Create a project"**
2. Preencha:
   - **Project name**: `telegram-bot` (ou qualquer nome)
   - **Region**: Escolha a mais próxima (ex: `South America`)
   - **PostgreSQL version**: Deixe o padrão (15 ou 16)
3. Clique em **"Create project"**
4. Aguarde a criação (alguns segundos)

### 3. Obter Connection String

1. No dashboard do projeto, você verá a **Connection string** automaticamente
2. Ela aparece no formato:
   ```
   postgresql://[user]:[password]@[hostname]/[database]?sslmode=require
   ```
3. **Copie a string completa**
4. Ela já vem com a senha gerada automaticamente

### 4. Configurar no .env

Edite o arquivo `.env` e altere a linha `DATABASE_URL`:

```bash
DATABASE_URL=postgresql://[user]:[password]@[hostname]/[database]?sslmode=require
```

**Substitua** `[user]`, `[password]`, `[hostname]` e `[database]` pelos valores da connection string que você copiou.

### 5. Testar Conexão

```bash
python test_db_connection.py
```

Se aparecer "✅ Conexão com banco de dados bem-sucedida!", está funcionando!

### 6. Iniciar o Bot

```bash
python main.py
```

O SQLAlchemy criará as tabelas automaticamente no primeiro uso.

---

## 💡 Vantagens do Neon

- ✅ PostgreSQL serverless (pausa quando não usado)
- ✅ 0.5 GB gratuito
- ✅ SSL incluso
- ✅ Mais rápido que Supabase em alguns casos
- ✅ Branching (cria cópias do banco)

## 🔍 Exemplo de Connection String

```
postgresql://neondb_owner:abc123xyz@ep-cool-darkness-123456.us-east-2.aws.neon.tech/neondb?sslmode=require
```

---

## 🆘 Problemas?

Se der erro de conexão:
1. Verifique se copiou a string completa
2. Verifique se o projeto está ativo no dashboard
3. Tente adicionar `?sslmode=require` no final da URL
4. Execute `python test_db_connection.py` para diagnosticar

---

**Pronto!** Agora você tem um banco PostgreSQL gratuito e serverless! 🎉

