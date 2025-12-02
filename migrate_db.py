"""
Script de migração para adicionar colunas ao banco de dados
"""
import sqlite3
import os
import config

def migrate_database():
    """Adiciona colunas faltantes ao banco de dados"""
    
    # Obter caminho do banco de dados
    db_path = config.DATABASE_URL.replace("sqlite:///", "")
    
    if not os.path.exists(db_path):
        print(f"Banco de dados não encontrado: {db_path}")
        print("O banco será criado automaticamente na primeira execução.")
        return
    
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    try:
        # Verificar colunas existentes
        cursor.execute("PRAGMA table_info(users)")
        columns = [row[1] for row in cursor.fetchall()]
        
        print(f"Colunas existentes na tabela users: {columns}")
        
        # Adicionar colunas se não existirem
        if "cpf_cnpj" not in columns:
            print("Adicionando coluna cpf_cnpj...")
            cursor.execute("ALTER TABLE users ADD COLUMN cpf_cnpj TEXT")
            print("✅ Coluna cpf_cnpj adicionada")
        else:
            print("✅ Coluna cpf_cnpj já existe")
        
        if "name" not in columns:
            print("Adicionando coluna name...")
            cursor.execute("ALTER TABLE users ADD COLUMN name TEXT")
            print("✅ Coluna name adicionada")
        else:
            print("✅ Coluna name já existe")
        
        if "email" not in columns:
            print("Adicionando coluna email...")
            cursor.execute("ALTER TABLE users ADD COLUMN email TEXT")
            print("✅ Coluna email adicionada")
        else:
            print("✅ Coluna email já existe")
        
        conn.commit()
        print("\n✅ Migração concluída com sucesso!")
        
    except Exception as e:
        conn.rollback()
        print(f"❌ Erro na migração: {e}")
        raise
    finally:
        conn.close()

if __name__ == "__main__":
    migrate_database()

