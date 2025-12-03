"""
Script para testar conexão com o banco de dados
"""
import os
from dotenv import load_dotenv
from sqlalchemy import create_engine, text
from sqlalchemy.exc import OperationalError

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///bot.db")

print("🔍 Testando conexão com o banco de dados...")
print(f"📋 URL: {DATABASE_URL[:50]}..." if len(DATABASE_URL) > 50 else f"📋 URL: {DATABASE_URL}")

try:
    engine = create_engine(DATABASE_URL, echo=False)
    
    # Tentar conectar
    with engine.connect() as conn:
        result = conn.execute(text("SELECT 1"))
        result.fetchone()
    
    print("✅ Conexão com banco de dados bem-sucedida!")
    
    # Se for PostgreSQL, mostrar informações
    if "postgresql" in DATABASE_URL.lower() or "postgres" in DATABASE_URL.lower():
        print("\n📊 Informações do PostgreSQL:")
        with engine.connect() as conn:
            result = conn.execute(text("SELECT version()"))
            version = result.fetchone()[0]
            print(f"   Versão: {version}")
            
            result = conn.execute(text("SELECT current_database()"))
            db_name = result.fetchone()[0]
            print(f"   Banco: {db_name}")
    
except OperationalError as e:
    print(f"\n❌ Erro de conexão: {e}")
    print("\n💡 Possíveis soluções:")
    
    if "could not translate host name" in str(e) or "Name or service not known" in str(e):
        print("   1. Verifique se o hostname está correto na URL")
        print("   2. Verifique se o banco Supabase está ATIVO (não pausado)")
        print("      - Acesse: https://supabase.com/dashboard")
        print("      - Se estiver pausado, clique em 'Resume'")
        print("   3. Verifique sua conexão com a internet")
        print("   4. Formato correto da URL Supabase:")
        print("      postgresql://postgres.xxxxx:SENHA@aws-0-sa-east-1.pooler.supabase.com:6543/postgres")
    
    elif "password authentication failed" in str(e):
        print("   1. Verifique se a senha está correta no .env")
        print("   2. A senha é a que você definiu ao criar o projeto no Supabase")
    
    elif "connection refused" in str(e).lower():
        print("   1. Verifique se a porta está correta (geralmente 6543 para pooler ou 5432 direto)")
        print("   2. Verifique se o IP está liberado no Supabase")
        print("      - Settings → Database → Connection pooling")
    
    else:
        print(f"   Erro específico: {e}")
    
    print("\n📝 Como obter a URL correta do Supabase:")
    print("   1. Acesse: https://supabase.com/dashboard")
    print("   2. Selecione seu projeto")
    print("   3. Vá em Settings → Database")
    print("   4. Role até 'Connection string'")
    print("   5. Selecione 'URI'")
    print("   6. Copie a string completa")
    print("   7. Substitua [YOUR-PASSWORD] pela senha do projeto")
    
except Exception as e:
    print(f"\n❌ Erro inesperado: {e}")
    import traceback
    traceback.print_exc()

