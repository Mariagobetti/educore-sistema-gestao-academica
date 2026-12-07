import sqlite3  # Importa a biblioteca nativa do Python para trabalhar com banco de dados SQLite
import os       # Importa a biblioteca para manipular caminhos de pastas e arquivos no sistema operacional

# Define o caminho padrão onde o arquivo do banco de dados será salvo
DB_PATH = os.path.join("data_base", "escola.db")

def conectar():
    # Garante que a pasta 'data_base' exista antes de tentar criar ou abrir o arquivo .db
    os.makedirs("data_base", exist_ok=True)
    # Abre e retorna a conexão ativa com o banco de dados SQLite
    return sqlite3.connect(DB_PATH)

def criar_tabelas():
    # Abre uma conexão com o banco de dados
    conn = conectar()
    # Cria um cursor, que é o objeto responsável por executar comandos SQL
    cursor = conn.cursor()
    
    # Executa o comando SQL para criar a tabela 'alunos' caso ela ainda não exista
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS alunos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,  -- Identificador único gerado automaticamente
            nome TEXT NOT NULL,                    -- Nome completo do aluno (obrigatório)
            data_nascimento TEXT NOT NULL,         -- Data de nascimento formatada (obrigatório)
            cpf TEXT UNIQUE NOT NULL,              -- CPF único por aluno (não permite duplicados)
            curso TEXT NOT NULL,                   -- Curso escolhido pelo aluno
            email TEXT UNIQUE NOT NULL,            -- E-mail único para login e notificações
            login TEXT UNIQUE NOT NULL,            -- Nome de usuário para acesso ao portal
            senha_hash TEXT NOT NULL,              -- Senha criptografada (nunca salva em texto puro)
            caminho_foto TEXT                      -- Caminho opcional da foto do aluno no computador
        )
    """)
    
    # Confirma e salva definitivamente a criação da tabela no arquivo do banco
    conn.commit()
    # Fecha a conexão com o banco para liberar memória e evitar bloqueios
    conn.close()