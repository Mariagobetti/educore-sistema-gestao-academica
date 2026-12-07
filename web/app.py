import os        # Importa módulo para manipulação de caminhos e diretórios do sistema operacional
import sys       # Importa módulo para ajustar o caminho de busca de pacotes (sys.path) do Python
import sqlite3   # Importa driver nativo do SQLite para configurar o modo de concorrência WAL
import tempfile  # Importa módulo para criar arquivos PDF temporários antes do download pelo navegador
from pathlib import Path  # Importa utilitário moderno para resolver caminhos absolutos entre pastas

# Localiza a pasta raiz do projeto (um nível acima da pasta 'web') e adiciona ao sys.path
# Isso permite importar os módulos 'models' e 'data_base' compartilhados com o sistema desktop
RAIZ_PROJETO = str(Path(__file__).resolve().parent.parent)
if RAIZ_PROJETO not in sys.path:
    sys.path.insert(0, RAIZ_PROJETO)

# Importa os recursos do microframework web Flask (rotas, templates, formulários, alertas e envio de arquivos)
from flask import Flask, render_template, request, redirect, url_for, flash, jsonify, send_file
from models.aluno import Aluno          # Importa o modelo de domínio com validação matemática de CPF e e-mail
from data_base import aluno_dao         # Importa o DAO responsável pelas operações SQL no banco SQLite
from services import documento_service  # Importa o serviço que gera o comprovante oficial de matrícula em PDF

# Inicializa a aplicação Flask e define uma chave secreta para exibir mensagens flash (alertas na tela)
app = Flask(__name__)
app.secret_key = "educore_portfolio_secret"

# Catálogo institucional de graduações em ordem alfabética exibido no carrossel e no formulário de inscrição
CURSOS_DISPONIVEIS = [
    {
        "nome": "Análise e Desenvolvimento de Sistemas",
        "imagem": "https://images.unsplash.com/photo-1555066931-4365d14bab8c?auto=format&fit=crop&w=900&q=80",
        "duracao": "5 Semestres (Tecnólogo)",
        "modalidade": "Semipresencial / EAD",
        "valor": "R$ 540,00/mês",
        "descricao": "Desenvolvimento full-stack, bancos de dados relacionais, APIs REST, cloud computing e metodologias ágeis."
    },
    {
        "nome": "Ciência da Computação",
        "imagem": "https://images.unsplash.com/photo-1518770660439-4636190af475?auto=format&fit=crop&w=900&q=80",
        "duracao": "8 Semestres (Bacharelado)",
        "modalidade": "Presencial",
        "valor": "R$ 950,00/mês",
        "descricao": "Algoritmos avançados, inteligência artificial, ciência de dados, compiladores e computação distribuída."
    },
    {
        "nome": "Engenharia de Software",
        "imagem": "https://images.unsplash.com/photo-1517694712202-14dd9538aa97?auto=format&fit=crop&w=900&q=80",
        "duracao": "8 Semestres (Bacharelado)",
        "modalidade": "Presencial / Semipresencial",
        "valor": "R$ 890,00/mês",
        "descricao": "Arquitetura de sistemas escaláveis, DevSecOps, engenharia de requisitos, qualidade e testes automatizados."
    },
    {
        "nome": "Sistemas de Informação",
        "imagem": "https://images.unsplash.com/photo-1460925895917-afdab827c52f?auto=format&fit=crop&w=900&q=80",
        "duracao": "8 Semestres (Bacharelado)",
        "modalidade": "Semipresencial / EAD",
        "valor": "R$ 780,00/mês",
        "descricao": "Gestão estratégica de TI corporativa, governança de dados, sistemas ERP e business intelligence."
    }
]


def _configurar_sqlite_wal():
    """Ativa o modo WAL (Write-Ahead Logging) no SQLite para evitar travamento quando Web e Desktop acessam juntos."""
    for pasta in ["data_base", "."]:
        if os.path.isdir(pasta):
            for arquivo in os.listdir(pasta):
                # Procura o arquivo de banco de dados (.db) na pasta do projeto
                if arquivo.endswith(".db"):
                    caminho_db = os.path.join(pasta, arquivo)
                    try:
                        conn = sqlite3.connect(caminho_db, timeout=10)
                        conn.execute("PRAGMA journal_mode=WAL;")  # Habilita leitura e escrita simultâneas
                        conn.close()
                    except Exception:
                        pass


# Executa a configuração de concorrência do SQLite logo na inicialização do servidor web
_configurar_sqlite_wal()


@app.route("/", methods=["GET"])
def index():
    """Rota principal que carrega o portal institucional com os cursos e o total atual de alunos matriculados."""
    total_alunos = len(aluno_dao.listar_alunos())
    return render_template("index.html", cursos=CURSOS_DISPONIVEIS, total_alunos=total_alunos)


@app.route("/health", methods=["GET"])
def health():
    """Endpoint de verificação de saúde (Healthcheck) utilizado pelo Docker para monitorar o container web."""
    return jsonify({"status": "ok", "servico": "educore-web"}), 200


@app.route("/matricular", methods=["POST"])
def matricular():
    """Recebe os dados do formulário web, valida as regras de negócio e grava no mesmo banco SQLite do desktop."""
    # Captura e remove espaços extras dos campos enviados via POST
    nome = request.form.get("nome", "").strip()
    nascimento = request.form.get("nascimento", "").strip()
    cpf = request.form.get("cpf", "").strip()
    curso = request.form.get("curso", "").strip()
    email = request.form.get("email", "").strip()

    # Instancia o objeto Aluno aplicando as mesmas validações do sistema desktop (CPF, data e e-mail)
    novo_aluno = Aluno(
        nome=nome,
        data_nascimento=nascimento,
        cpf=cpf,
        curso=curso,
        email=email,
        senha="123456"
    )

    # Verifica se todos os campos são válidos antes de tentar inserir no banco
    valido, erro = novo_aluno.validar()
    if not valido:
        flash(erro, "erro")
        return redirect(url_for("index") + "#inscricao")

    try:
        # Grava o novo aluno no SQLite; o painel desktop detectará esse registro automaticamente
        aluno_dao.inserir_aluno(*novo_aluno.para_tupla_insercao())
        cpf_limpo = "".join(filter(str.isdigit, cpf))
        # Envia mensagem de sucesso concatenada com a URL para download imediato do comprovante em PDF
        flash(f"Inscrição confirmada com sucesso!||/baixar-comprovante/{cpf_limpo}", "sucesso")
    except Exception as e:
        # Trata erro de duplicidade (CPF ou e-mail já cadastrado) de forma amigável para o usuário
        if "UNIQUE constraint failed" in str(e):
            flash("Este CPF ou e-mail já está matriculado na base da EduCore.", "erro")
        else:
            flash(f"Erro ao processar matrícula: {e}", "erro")

    # Redireciona de volta para a âncora do formulário na página inicial
    return redirect(url_for("index") + "#inscricao")


@app.route("/consultar-matricula", methods=["GET"])
def consultar_matricula():
    """API interna (JSON) chamada pelo modal 'Sou já aluno' para consultar o status da matrícula pelo CPF."""
    # Extrai apenas os dígitos numéricos do CPF informado na consulta
    cpf_digitos = "".join(filter(str.isdigit, request.args.get("cpf", "")))
    if len(cpf_digitos) != 11:
        return jsonify({"encontrado": False, "mensagem": "Informe um CPF válido com 11 dígitos."})

    # Percorre os registros do banco comparando o CPF limpo
    for aluno in aluno_dao.listar_alunos():
        cpf_banco = "".join(filter(str.isdigit, str(aluno[3])))
        if cpf_banco == cpf_digitos:
            return jsonify({
                "encontrado": True,
                "ra": f"#{int(aluno[0]):05d}",
                "nome": aluno[1],
                "curso": aluno[4],
                "email": aluno[5],
                "pdf_url": f"/baixar-comprovante/{cpf_digitos}"
            })

    return jsonify({"encontrado": False, "mensagem": "Nenhuma matrícula localizada para este CPF."})


@app.route("/baixar-comprovante/<cpf>", methods=["GET"])
def baixar_comprovante(cpf):
    """Gera o PDF oficial de comprovante de matrícula sob demanda e envia para download no navegador."""
    cpf_digitos = "".join(filter(str.isdigit, cpf))
    for aluno in aluno_dao.listar_alunos():
        cpf_banco = "".join(filter(str.isdigit, str(aluno[3])))
        if cpf_banco == cpf_digitos:
            # Cria um caminho temporário no sistema operacional para gerar o PDF
            temp_pdf = os.path.join(tempfile.gettempdir(), f"comprovante_educore_{cpf_digitos}.pdf")
            # Reaproveita o mesmo serviço de geração de PDF utilizado no aplicativo desktop
            documento_service.exportar_comprovante_individual(temp_pdf, aluno)
            return send_file(
                temp_pdf,
                as_attachment=True,
                download_name=f"Comprovante_Matricula_{aluno[1].replace(' ', '_')}.pdf"
            )

    flash("Comprovante não encontrado para o CPF informado.", "erro")
    return redirect(url_for("index"))


# Ponto de entrada do servidor Flask acessível externamente (0.0.0.0) na porta 5000 (local e Docker)
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)