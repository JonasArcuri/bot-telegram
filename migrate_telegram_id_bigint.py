"""
Script para migrar telegram_id de INTEGER para BIGINT
Resolve erro: integer out of range para IDs grandes do Telegram
"""
from sqlalchemy import create_engine, text
from sqlalchemy.exc import OperationalError
import config

def migrate_telegram_id():
    """Migra a coluna telegram_id para BIGINT"""
    
    print("🔧 Iniciando migração de telegram_id para BIGINT...")
    
    # Conectar ao banco
    engine = create_engine(config.DATABASE_URL, echo=False)
    
    try:
        with engine.connect() as conn:
            # Verificar se é PostgreSQL
            if "postgresql" in config.DATABASE_URL.lower() or "postgres" in config.DATABASE_URL.lower():
                print("📊 Banco PostgreSQL detectado")
                
                # Verificar tipo atual da coluna
                result = conn.execute(text("""
                    SELECT data_type 
                    FROM information_schema.columns 
                    WHERE table_name = 'users' 
                    AND column_name = 'telegram_id'
                """))
                
                current_type = result.fetchone()
                if current_type:
                    print(f"📋 Tipo atual: {current_type[0]}")
                    
                    if current_type[0] == 'bigint':
                        print("✅ Coluna já é BIGINT, não é necessário migrar")
                        return
                
                # Alterar tipo da coluna
                print("🔄 Alterando tipo de INTEGER para BIGINT...")
                conn.execute(text("ALTER TABLE users ALTER COLUMN telegram_id TYPE BIGINT"))
                conn.commit()
                print("✅ Migração concluída com sucesso!")
                
            elif "sqlite" in config.DATABASE_URL.lower():
                print("📊 Banco SQLite detectado")
                print("ℹ️  SQLite não precisa de migração (suporta números grandes nativamente)")
                print("✅ Nenhuma ação necessária")
                
            else:
                print("⚠️  Tipo de banco não reconhecido")
                print("💡 Se for MySQL/MariaDB, execute manualmente:")
                print("   ALTER TABLE users MODIFY telegram_id BIGINT")
                
    except OperationalError as e:
        if "does not exist" in str(e).lower() or "no such table" in str(e).lower():
            print("⚠️  Tabela 'users' não existe ainda")
            print("💡 Execute o bot uma vez para criar as tabelas, depois rode este script novamente")
        else:
            print(f"❌ Erro na migração: {e}")
            raise
    except Exception as e:
        print(f"❌ Erro inesperado: {e}")
        raise

if __name__ == "__main__":
    migrate_telegram_id()

