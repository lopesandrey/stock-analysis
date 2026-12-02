"""
Migration to add authentication support.

Adds:
1. Users table
2. magic_link_tokens table
3. user_id column in the portfolios table
4. Default user for existing data
"""

import sqlite3
from pathlib import Path
import uuid
from datetime import datetime


def get_db_path() -> Path:
    """Return database path."""
    return Path(__file__).parent.parent / "simulator.db"


def get_auth_db_path() -> Path:
    """Return authentication database path."""
    return Path(__file__).parent.parent / "auth.db"


def migrate_up():
    """Run the migration."""
    db_path = get_db_path()
    auth_db_path = get_auth_db_path()
    
    print("=" * 60)
    print("📦 MIGRAÇÃO: Adicionando suporte a autenticação")
    print("=" * 60)
    
    # 1. Create authentication database
    print("\n1. Criando banco de autenticação...")
    auth_db_path.parent.mkdir(parents=True, exist_ok=True)
    
    conn_auth = sqlite3.connect(str(auth_db_path))
    conn_auth.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id TEXT PRIMARY KEY,
            email TEXT UNIQUE NOT NULL,
            name TEXT,
            phone TEXT,
            birth_date TEXT,
            is_active INTEGER DEFAULT 1,
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL,
            last_login_at TEXT
        )
    """)
    conn_auth.execute("""
        CREATE INDEX IF NOT EXISTS idx_users_email ON users(email)
    """)
    conn_auth.execute("""
        CREATE TABLE IF NOT EXISTS magic_link_tokens (
            id TEXT PRIMARY KEY,
            user_id TEXT NOT NULL,
            token TEXT UNIQUE NOT NULL,
            expires_at TEXT NOT NULL,
            used_at TEXT,
            created_at TEXT NOT NULL,
            FOREIGN KEY (user_id) REFERENCES users(id)
        )
    """)
    conn_auth.execute("""
        CREATE INDEX IF NOT EXISTS idx_tokens_token ON magic_link_tokens(token)
    """)
    conn_auth.execute("""
        CREATE INDEX IF NOT EXISTS idx_tokens_user ON magic_link_tokens(user_id)
    """)
    conn_auth.commit()
    print("   ✅ Tabelas users e magic_link_tokens criadas")
    
    # 2. Create default user
    print("\n2. Criando usuário padrão...")
    default_user_id = str(uuid.uuid4())
    default_email = "admin@b3analysis.local"
    now = datetime.utcnow().isoformat() + "Z"
    
    # Check whether it already exists
    cursor = conn_auth.execute(
        "SELECT id FROM users WHERE email = ?",
        (default_email,)
    )
    existing = cursor.fetchone()
    
    if existing:
        default_user_id = existing[0]
        print(f"   ⚠️  Usuário padrão já existe: {default_email}")
    else:
        conn_auth.execute(
            """
            INSERT INTO users (id, email, name, is_active, created_at, updated_at)
            VALUES (?, ?, ?, 1, ?, ?)
            """,
            (default_user_id, default_email, "Admin", now, now)
        )
        conn_auth.commit()
        print(f"   ✅ Usuário padrão criado: {default_email}")
    
    conn_auth.close()
    
    # 3. Add user_id column to the portfolios table
    print("\n3. Adicionando coluna user_id em portfolios...")
    
    if not db_path.exists():
        print("   ⚠️  Banco simulator.db não existe - pulando migração de portfolios")
    else:
        conn_sim = sqlite3.connect(str(db_path))
        
        # Check whether the column already exists
        cursor = conn_sim.execute("PRAGMA table_info(portfolios)")
        columns = [col[1] for col in cursor.fetchall()]
        
        if "user_id" in columns:
            print("   ⚠️  Coluna user_id já existe")
        else:
            # Add column
            conn_sim.execute(
                "ALTER TABLE portfolios ADD COLUMN user_id TEXT"
            )
            print("   ✅ Coluna user_id adicionada")
        
        # 4. Associate existing portfolios with the default user
        print("\n4. Associando portfolios existentes ao usuário padrão...")
        cursor = conn_sim.execute(
            "UPDATE portfolios SET user_id = ? WHERE user_id IS NULL",
            (default_user_id,)
        )
        conn_sim.commit()
        print(f"   ✅ {cursor.rowcount} portfolio(s) atualizado(s)")
        
        # Create index for user_id
        conn_sim.execute("""
            CREATE INDEX IF NOT EXISTS idx_portfolios_user_id 
            ON portfolios(user_id)
        """)
        conn_sim.commit()
        print("   ✅ Índice idx_portfolios_user_id criado")
        
        conn_sim.close()
    
    print("\n" + "=" * 60)
    print("✅ MIGRAÇÃO CONCLUÍDA COM SUCESSO!")
    print("=" * 60)
    print(f"\n📧 Usuário padrão: {default_email}")
    print(f"🔑 ID do usuário: {default_user_id}")
    print("\n💡 Para fazer login:")
    print("   1. Acesse /auth/login no frontend")
    print("   2. Digite o email: admin@b3analysis.local")
    print("   3. O link será exibido no console do backend (modo dev)")
    print()


def migrate_down():
    """Revert the migration."""
    db_path = get_db_path()
    auth_db_path = get_auth_db_path()
    
    print("=" * 60)
    print("⏪ REVERTENDO MIGRAÇÃO: Autenticação")
    print("=" * 60)
    
    # Remove user_id column (SQLite does not support DROP COLUMN directly)
    # Would require recreating the table
    print("\n⚠️  SQLite não suporta DROP COLUMN")
    print("   A coluna user_id permanecerá na tabela portfolios")
    
    # Remove authentication database
    if auth_db_path.exists():
        auth_db_path.unlink()
        print("\n✅ Banco auth.db removido")
    
    print("\n" + "=" * 60)
    print("✅ REVERSÃO CONCLUÍDA")
    print("=" * 60)


if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1 and sys.argv[1] == "down":
        migrate_down()
    else:
        migrate_up()
