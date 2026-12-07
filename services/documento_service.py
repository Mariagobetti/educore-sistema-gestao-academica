import csv                         # Importa módulo nativo para leitura e escrita de planilhas CSV
import os                          # Importa módulo para manipulação de diretórios e verificação de fontes no disco
import xml.etree.ElementTree as ET # Importa construtor de árvore XML nativo do Python
from xml.dom import minidom        # Importa formatador para indentar o arquivo XML gerado
import openpyxl                    # Importa biblioteca para ler e gerar planilhas Excel (.xlsx)
from fpdf import FPDF              # Importa biblioteca para gerar documentos PDF
from docx import Document          # Importa biblioteca para gerar documentos Microsoft Word (.docx)
from data_base import aluno_dao    # Importa o DAO para consultar e inserir registros no banco SQLite


def formatar_cpf(cpf: str) -> str:
    """Converte uma sequência de 11 dígitos na máscara visual padrão 000.000.000-00."""
    digitos = "".join(filter(str.isdigit, str(cpf)))
    if len(digitos) == 11:
        return f"{digitos[:3]}.{digitos[3:6]}.{digitos[6:9]}-{digitos[9:]}"
    return str(cpf)


def _garantir_diretorio(caminho_saida: str):
    """Garante que a pasta onde o relatório será salvo exista antes de gravar o arquivo."""
    diretorio = os.path.dirname(os.path.abspath(caminho_saida))
    os.makedirs(diretorio, exist_ok=True)


def _obter_linhas_exportacao() -> list:
    """Busca todos os alunos no banco e retorna uma lista padronizada com CPF formatado para CSV e Excel."""
    alunos = aluno_dao.listar_alunos()
    linhas = []
    for a in alunos:
        linhas.append([
            a[0],                          # ID / Matrícula
            a[1],                          # Nome completo
            a[2],                          # Data de nascimento
            formatar_cpf(a[3]),            # CPF com máscara visual
            a[4],                          # Curso matriculado
            a[5] if len(a) > 5 else ""     # E-mail institucional
        ])
    return linhas


def _carregar_fonte_pdf(pdf: FPDF) -> str:
    """Carrega fonte TrueType com suporte a acentos PT-BR tanto no Windows quanto no Linux (container Docker)."""
    caminhos_fontes = [
        (r"C:\Windows\Fonts\arial.ttf", r"C:\Windows\Fonts\arialbd.ttf", "ArialWin"),
        ("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
         "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", "DejaVu")
    ]
    for regular, negrito, nome in caminhos_fontes:
        if os.path.exists(regular) and os.path.exists(negrito):
            pdf.add_font(nome, "", regular)
            pdf.add_font(nome, "B", negrito)
            return nome
    # Fallback padrão caso nenhuma fonte TrueType esteja instalada no sistema
    return "Helvetica"


def importar_arquivo(caminho: str) -> int:
    """Lê uma planilha CSV ou Excel (.xlsx) e insere os alunos válidos no banco de dados."""
    inseridos = 0
    linhas = []

    # Caso o arquivo escolhido seja CSV separado por ponto e vírgula
    if caminho.endswith(".csv"):
        with open(caminho, mode="r", encoding="utf-8-sig") as f:
            leitor = csv.reader(f, delimiter=";")
            next(leitor, None)  # Ignora a linha de cabeçalho
            linhas = list(leitor)

    # Caso o arquivo escolhido seja pasta de trabalho Excel (.xlsx)
    elif caminho.endswith(".xlsx"):
        wb = openpyxl.load_workbook(caminho)
        ws = wb.active
        linhas = list(ws.iter_rows(min_row=2, values_only=True))  # Lê a partir da 2ª linha

    # Percorre cada registro lido e tenta gravar no banco
    for row in linhas:
        if row and len(row) >= 5:
            nome, nasc, cpf, curso, email = row[0], str(row[1]), str(row[2]), row[3], row[4]
            login = row[5] if len(row) > 5 and row[5] else cpf
            senha = str(row[6]) if len(row) > 6 and row[6] else "123456"
            try:
                aluno_dao.inserir_aluno(nome, nasc, cpf, curso, email, login, senha)
                inseridos += 1
            except Exception:
                # Ignora registros duplicados (mesmo CPF ou e-mail) e segue para o próximo
                continue

    return inseridos


def exportar_pdf(caminho_saida: str):
    """Gera o relatório geral de alunos matriculados em formato PDF tabular."""
    _garantir_diretorio(caminho_saida)
    alunos = aluno_dao.listar_alunos()

    pdf = FPDF()
    pdf.add_page()
    nome_fonte = _carregar_fonte_pdf(pdf)

    # Escreve o título principal centralizado no topo da página
    pdf.set_font(nome_fonte, "B", 14)
    pdf.cell(0, 10, "Relatório de Alunos Cadastrados", ln=True, align="C")
    pdf.ln(5)

    # Desenha a linha de cabeçalho da tabela
    pdf.set_font(nome_fonte, "B", 9)
    pdf.cell(12, 8, "ID", border=1)
    pdf.cell(55, 8, "Nome", border=1)
    pdf.cell(28, 8, "Nascimento", border=1)
    pdf.cell(35, 8, "CPF", border=1)
    pdf.cell(60, 8, "Curso", border=1, ln=True)

    # Preenche uma linha para cada aluno cadastrado
    pdf.set_font(nome_fonte, "", 9)
    for a in alunos:
        pdf.cell(12, 8, str(a[0]), border=1)
        pdf.cell(55, 8, str(a[1])[:28], border=1)
        pdf.cell(28, 8, str(a[2]), border=1)
        pdf.cell(35, 8, formatar_cpf(a[3]), border=1)
        pdf.cell(60, 8, str(a[4])[:30], border=1, ln=True)

    pdf.output(caminho_saida)


def exportar_docx(caminho_saida: str):
    """Gera o relatório geral de alunos matriculados em documento Microsoft Word (.docx)."""
    _garantir_diretorio(caminho_saida)
    alunos = aluno_dao.listar_alunos()

    doc = Document()
    doc.add_heading("Relatório de Alunos Cadastrados", level=1)

    # Cria tabela com bordas visíveis e 6 colunas
    tabela = doc.add_table(rows=1, cols=6)
    tabela.style = "Table Grid"

    cabecalhos = ["ID", "Nome", "Data Nascimento", "CPF", "Curso", "E-mail"]
    for i, titulo in enumerate(cabecalhos):
        tabela.rows[0].cells[i].text = titulo

    # Adiciona uma nova linha na tabela Word para cada aluno
    for a in alunos:
        row_cells = tabela.add_row().cells
        row_cells[0].text = str(a[0])
        row_cells[1].text = str(a[1])
        row_cells[2].text = str(a[2])
        row_cells[3].text = formatar_cpf(a[3])
        row_cells[4].text = str(a[4])
        row_cells[5].text = str(a[5]) if len(a) > 5 else ""

    doc.save(caminho_saida)


def exportar_csv(caminho_saida: str):
    """Gera planilha CSV separada por ponto e vírgula com codificação UTF-8 BOM (compatível com Excel PT-BR)."""
    _garantir_diretorio(caminho_saida)
    with open(caminho_saida, mode="w", newline="", encoding="utf-8-sig") as f:
        escritor = csv.writer(f, delimiter=";")
        escritor.writerow(["ID", "Nome", "Data de Nascimento", "CPF", "Curso", "E-mail"])
        escritor.writerows(_obter_linhas_exportacao())


def exportar_xlsx(caminho_saida: str):
    """Gera planilha nativa do Excel (.xlsx) com ajuste automático da largura das colunas."""
    _garantir_diretorio(caminho_saida)
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Alunos Matriculados"

    # Adiciona cabeçalho e todas as linhas formatadas
    ws.append(["ID", "Nome", "Data de Nascimento", "CPF", "Curso", "E-mail"])
    for linha in _obter_linhas_exportacao():
        ws.append(linha)

    # Percorre todas as colunas e define a largura com base no maior texto da coluna
    for col in ws.columns:
        max_len = max((len(str(cell.value or "")) for cell in col), default=10)
        ws.column_dimensions[col[0].column_letter].width = max_len + 4

    wb.save(caminho_saida)


def exportar_xml(caminho_saida: str):
    """Exporta a base de alunos em estrutura XML indentada para integração com outros sistemas."""
    _garantir_diretorio(caminho_saida)
    alunos = aluno_dao.listar_alunos()

    # Cria o elemento raiz <educore_matriculas>
    raiz = ET.Element("educore_matriculas")
    for a in alunos:
        aluno_el = ET.SubElement(raiz, "aluno", id=str(a[0]))
        ET.SubElement(aluno_el, "nome").text = str(a[1])
        ET.SubElement(aluno_el, "nascimento").text = str(a[2])
        ET.SubElement(aluno_el, "cpf").text = formatar_cpf(a[3])
        ET.SubElement(aluno_el, "curso").text = str(a[4])
        ET.SubElement(aluno_el, "email").text = str(a[5]) if len(a) > 5 else ""

    # Formata o XML com quebras de linha e recuo de 2 espaços antes de salvar
    xml_bruto = ET.tostring(raiz, encoding="utf-8")
    xml_formatado = minidom.parseString(xml_bruto).toprettyxml(indent="  ", encoding="utf-8")

    with open(caminho_saida, "wb") as f:
        f.write(xml_formatado)


def exportar_comprovante_individual(caminho_saida: str, aluno: tuple):
    """Gera o Comprovante Oficial de Matrícula individual em PDF (usado no Desktop e no Portal Web)."""
    _garantir_diretorio(caminho_saida)
    pdf = FPDF()
    pdf.add_page()
    nome_fonte = _carregar_fonte_pdf(pdf)

    # Cabeçalho institucional
    pdf.set_font(nome_fonte, "B", 16)
    pdf.cell(0, 12, "EDUCORE - COMPROVANTE DE MATRÍCULA", ln=True, align="C")
    pdf.ln(6)

    # Lista de dados acadêmicos exibidos em células com borda
    pdf.set_font(nome_fonte, "", 11)
    campos = [
        f"Matrícula (RA): #{int(aluno[0]):05d}",
        f"Nome Completo: {aluno[1]}",
        f"Data de Nascimento: {aluno[2]}",
        f"CPF: {formatar_cpf(aluno[3])}",
        f"Curso Matriculado: {aluno[4]}",
        f"E-mail Institucional: {aluno[5]}",
        "Situação Acadêmica: ATIVO"
    ]
    for linha in campos:
        pdf.cell(0, 9, linha, border=1, ln=True)

    # Rodapé de autenticidade eletrônica
    pdf.ln(8)
    pdf.set_font(nome_fonte, "", 9)
    pdf.cell(0, 8, "Documento gerado eletronicamente pelo Portal do Estudante EduCore.", ln=True, align="C")
    pdf.output(caminho_saida)