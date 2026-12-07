import hashlib  # Importa a biblioteca de criptografia para proteger as senhas dos alunos
from data_base.conexao import conectar  # Importa a função de conexão criada no arquivo conexao.py

def gerar_hash(senha: str) -> str:
    # Converte a senha em texto para bytes (UTF-8) e gera um código criptografado SHA-256
    return hashlib.sha256(senha.encode("utf-8")).hexdigest()

def inserir_aluno(nome, data_nasc, cpf, curso, email, login, senha, foto=""):
    # Abre conexão com o banco de dados
    conn = conectar()
    cursor = conn.cursor()
    
    # Insere um novo registro de aluno usando '?' para evitar ataques de SQL Injection
    cursor.execute("""
        INSERT INTO alunos (nome, data_nascimento, cpf, curso, email, login, senha_hash, caminho_foto)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, (nome, data_nasc, cpf, curso, email, login, gerar_hash(senha), foto))
    
    # Salva a inserção no banco e encerra a conexão
    conn.commit()
    conn.close()

def autenticar_aluno(login: str, senha: str):
    # Abre conexão para validar as credenciais digitadas na tela de login
    conn = conectar()
    cursor = conn.cursor()
    
    # Busca um aluno que tenha exatamente o mesmo login e a mesma senha criptografada
    cursor.execute("""
        SELECT id, nome, email, curso FROM alunos
        WHERE login = ? AND senha_hash = ?
    """, (login, gerar_hash(senha)))
    
    # Retorna a linha do aluno encontrado (ou None se o login/senha estiverem errados)
    usuario = cursor.fetchone()
    conn.close()
    return usuario

def listar_alunos():
    # Abre conexão para consultar todos os alunos cadastrados
    conn = conectar()
    cursor = conn.cursor()
    
    # Seleciona os dados principais ordenando em ordem alfabética pelo nome
    cursor.execute("SELECT id, nome, data_nascimento, cpf, curso, email, login FROM alunos ORDER BY nome ASC")
    
    # Recupera todas as linhas encontradas em formato de lista de tuplas
    dados = cursor.fetchall()
    conn.close()
    return dados

def atualizar_aluno(id_aluno, nome, data_nasc, cpf, curso, email):
    # Abre conexão para editar os dados de um aluno já existente
    conn = conectar()
    cursor = conn.cursor()
    
    # Atualiza os campos do aluno filtrando pelo seu ID exclusivo
    cursor.execute("""
        UPDATE alunos
        SET nome=?, data_nascimento=?, cpf=?, curso=?, email=?
        WHERE id=?
    """, (nome, data_nasc, cpf, curso, email, id_aluno))
    
    # Confirma a alteração e fecha a conexão
    conn.commit()
    conn.close()

def deletar_aluno(id_aluno):
    # Abre conexão para remover um registro do banco
    conn = conectar()
    cursor = conn.cursor()
    
    # Exclui definitivamente o aluno correspondente ao ID informado
    cursor.execute("DELETE FROM alunos WHERE id=?", (id_aluno,))
    
    # Salva a exclusão e fecha a conexão
    conn.commit()
    conn.close()