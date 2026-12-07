import ttkbootstrap as ttk                                           # Importa framework visual moderno baseado em Bootstrap
from ttkbootstrap.constants import *                                # Importa constantes de estilo (PRIMARY, DANGER, INFO, etc.)
from tkinter import Menu, messagebox, filedialog as fd              # Importa menu suspenso, caixas de alerta e diálogos de arquivo
from data_base import aluno_dao                                     # Importa operações CRUD do banco SQLite
from models.aluno import Aluno                                      # Importa modelo com validação matemática de CPF e e-mail
from services import documento_service, email_service               # Importa serviços de exportação e envio de confirmação
from views.tela_login import JanelaPortalAluno, aplicar_mascara_cpf # Importa modal do Portal do Aluno e máscara de CPF
from views.animacoes import mostrar_toast                           # Importa notificação flutuante animada (toast)


class SistemaCadastroApp:
    def __init__(self, root):
        # Inicializa a janela principal do sistema administrativo
        self.root = root
        self.root.title("EduCore  |  Sistema Corporativo de Gestão Acadêmica")
        self.root.minsize(1180, 700)
        self.root.resizable(True, True)

        # Tenta abrir a janela maximizada no Windows; usa tamanho padrão caso rode em Linux/Docker
        try:
            self.root.state("zoomed")
        except Exception:
            self.root.geometry("1300x760")

        # Variáveis de controle de estado da interface
        self.id_selecionado = None
        self.tema_escuro = False
        self.tela_cheia = False

        # Configura fontes e altura das linhas da tabela Treeview
        self._configurar_estilos_customizados()

        # Atalhos de teclado: F11 alterna Tela Cheia e Esc sai da Tela Cheia
        self.root.bind("<F11>", self.alternar_tela_cheia)
        self.root.bind("<Escape>", self.sair_tela_cheia)

        # Constrói os componentes visuais e inicia a sincronização automática com o banco
        self._construir_sidebar()
        self._construir_area_principal()
        self.carregar_tabela()
        self._sincronizar_automaticamente()

    def _configurar_estilos_customizados(self):
        """Define altura confortável para as linhas da tabela e destaque em negrito nos cabeçalhos."""
        style = self.root.style
        style.configure("Treeview", rowheight=32, font=("Segoe UI", 9))
        style.configure("Treeview.Heading", font=("Segoe UI", 9, "bold"), padding=(8, 8))

    def _construir_sidebar(self):
        """Constrói a barra lateral esquerda escura com identidade institucional, menu de exportação e temas."""
        sidebar = ttk.Frame(self.root, width=240, bootstyle=DARK)
        sidebar.pack(side=LEFT, fill=Y)
        sidebar.pack_propagate(False)  # Mantém a largura fixa de 240px

        # Bloco superior com logotipo e subtítulo da instituição
        bloco_logo = ttk.Frame(sidebar, padding=(22, 24), bootstyle=DARK)
        bloco_logo.pack(fill=X)

        ttk.Label(
            bloco_logo,
            text="🎓 EDUCORE",
            font=("Segoe UI", 17, "bold"),
            bootstyle=(INVERSE, DARK)
        ).pack(anchor=W)

        ttk.Label(
            bloco_logo,
            text="Plataforma de Gestão Acadêmica",
            font=("Segoe UI", 8),
            bootstyle=(INVERSE, DARK)
        ).pack(anchor=W, pady=(2, 0))

        ttk.Separator(sidebar, orient=HORIZONTAL).pack(fill=X, padx=16, pady=(0, 16))

        # Área de botões de navegação e relatórios
        menu_frame = ttk.Frame(sidebar, padding=(16, 4), bootstyle=DARK)
        menu_frame.pack(fill=X)

        ttk.Label(
            menu_frame,
            text="NAVEGAÇÃO & RELATÓRIOS",
            font=("Segoe UI", 8, "bold"),
            bootstyle=(INVERSE, DARK)
        ).pack(anchor=W, pady=(0, 10))

        # Botão para abrir o Portal do Aluno (Carteirinha Digital)
        ttk.Button(
            menu_frame,
            text="👤  Portal do Aluno",
            command=self.abrir_portal_aluno,
            bootstyle=PRIMARY,
            padding=(12, 11),
            cursor="hand2"
        ).pack(fill=X, pady=(0, 10))

        # Botão único com Menu Suspenso agrupando todos os formatos de exportação
        self.btn_exportar = ttk.Menubutton(
            menu_frame,
            text="☰  Exportar Relatório",
            bootstyle=(INFO, OUTLINE),
            padding=(12, 10),
            cursor="hand2"
        )
        self.btn_exportar.pack(fill=X, pady=(0, 14))

        # Configura as opções internas do menu suspenso (PDF, DOCX, CSV, XLSX e XML)
        self.menu_exportar = Menu(
            self.btn_exportar,
            tearoff=0,
            font=("Segoe UI", 9),
            bg="#212529",
            fg="#f8f9fa",
            activebackground="#0d6efd",
            activeforeground="#ffffff",
            bd=0
        )
        self.menu_exportar.add_command(label="📄  Relatório em PDF (.pdf)", command=self.gerar_pdf)
        self.menu_exportar.add_command(label="📝  Relatório em Word (.docx)", command=self.gerar_docx)
        self.menu_exportar.add_separator()
        self.menu_exportar.add_command(label="📊  Planilha CSV (.csv)", command=self.gerar_csv)
        self.menu_exportar.add_command(label="📗  Planilha Excel (.xlsx)", command=self.gerar_xlsx)
        self.menu_exportar.add_command(label="🗂️  Arquivo XML (.xml)", command=self.gerar_xml)
        self.btn_exportar["menu"] = self.menu_exportar

        ttk.Separator(menu_frame, orient=HORIZONTAL).pack(fill=X, pady=(0, 14))

        # Botão para popular rapidamente a base com alunos fictícios de demonstração
        ttk.Button(
            menu_frame,
            text="🎲  Gerar Dados Demo",
            command=self.gerar_dados_demo,
            bootstyle=(SUCCESS, OUTLINE),
            padding=(12, 9),
            cursor="hand2"
        ).pack(fill=X)

        # Rodapé da sidebar com interruptores de Tela Cheia e Modo Escuro
        rodape_side = ttk.Frame(sidebar, padding=(18, 20), bootstyle=DARK)
        rodape_side.pack(side=BOTTOM, fill=X)

        ttk.Separator(rodape_side, orient=HORIZONTAL).pack(fill=X, pady=(0, 14))

        linha_full = ttk.Frame(rodape_side, bootstyle=DARK)
        linha_full.pack(fill=X, pady=(0, 10))
        self.chk_fullscreen = ttk.Checkbutton(
            linha_full,
            bootstyle="info-round-toggle",
            command=self.alternar_tela_cheia
        )
        self.chk_fullscreen.pack(side=LEFT)
        ttk.Label(linha_full, text="Tela Cheia (F11)", font=("Segoe UI", 9), bootstyle=(INVERSE, DARK)).pack(side=LEFT, padx=(6, 0))

        linha_tema = ttk.Frame(rodape_side, bootstyle=DARK)
        linha_tema.pack(fill=X)
        self.chk_tema = ttk.Checkbutton(
            linha_tema,
            bootstyle="primary-round-toggle",
            command=self.alternar_tema
        )
        self.chk_tema.pack(side=LEFT)
        ttk.Label(linha_tema, text="Modo Escuro", font=("Segoe UI", 9), bootstyle=(INVERSE, DARK)).pack(side=LEFT, padx=(6, 0))

    def _construir_area_principal(self):
        """Monta a área direita com cabeçalho, cartões KPI, ficha cadastral, tabela e gráfico."""
        area_dir = ttk.Frame(self.root, padding=(24, 16))
        area_dir.pack(side=RIGHT, fill=BOTH, expand=True)

        # Cabeçalho superior da área de trabalho
        topo = ttk.Frame(area_dir)
        topo.pack(fill=X, pady=(0, 12))

        bloco_titulo = ttk.Frame(topo)
        bloco_titulo.pack(side=LEFT)

        ttk.Label(
            bloco_titulo,
            text="Painel de Matrículas e Controle Acadêmico",
            font=("Segoe UI", 17, "bold"),
            bootstyle=PRIMARY
        ).pack(anchor=W)

        ttk.Label(
            bloco_titulo,
            text="Gerencie registros estudantis, emita documentos oficiais e acompanhe métricas em tempo real",
            font=("Segoe UI", 9),
            bootstyle=SECONDARY
        ).pack(anchor=W)

        # Cria os 3 cartões de métricas estatísticas no topo
        self._construir_kpi_cards(area_dir)

        # Divide o corpo entre formulário (esquerda) e tabela + gráfico (direita)
        corpo = ttk.Frame(area_dir)
        corpo.pack(fill=BOTH, expand=True, pady=(12, 0))

        self._construir_formulario(corpo)
        self._construir_tabela(corpo)

    def _construir_kpi_cards(self, parent):
        """Constrói os 3 cartões indicadores (Total de Alunos, Cursos Ativos e Última Matrícula)."""
        linha_kpi = ttk.Frame(parent)
        linha_kpi.pack(fill=X)

        card1 = ttk.Labelframe(linha_kpi, text="  👥 Total de Alunos  ", padding=(16, 8), bootstyle=PRIMARY)
        card1.pack(side=LEFT, expand=True, fill=X, padx=(0, 12))
        self.lbl_kpi_total = ttk.Label(card1, text="0", font=("Segoe UI", 18, "bold"), bootstyle=PRIMARY)
        self.lbl_kpi_total.pack(anchor=W)
        ttk.Label(card1, text="Estudantes ativos na base", font=("Segoe UI", 8), bootstyle=SECONDARY).pack(anchor=W)

        card2 = ttk.Labelframe(linha_kpi, text="  📚 Cursos Ativos  ", padding=(16, 8), bootstyle=INFO)
        card2.pack(side=LEFT, expand=True, fill=X, padx=(0, 12))
        self.lbl_kpi_cursos = ttk.Label(card2, text="0", font=("Segoe UI", 18, "bold"), bootstyle=INFO)
        self.lbl_kpi_cursos.pack(anchor=W)
        ttk.Label(card2, text="Graduações com matrículas", font=("Segoe UI", 8), bootstyle=SECONDARY).pack(anchor=W)

        card3 = ttk.Labelframe(linha_kpi, text="  🆕 Última Matrícula  ", padding=(16, 8), bootstyle=SUCCESS)
        card3.pack(side=LEFT, expand=True, fill=X)
        self.lbl_kpi_ultimo = ttk.Label(card3, text="Nenhum registro", font=("Segoe UI", 13, "bold"), bootstyle=SUCCESS)
        self.lbl_kpi_ultimo.pack(anchor=W, pady=(4, 2))
        ttk.Label(card3, text="Cadastro mais recente", font=("Segoe UI", 8), bootstyle=SECONDARY).pack(anchor=W)

    def _construir_formulario(self, parent):
        """Constrói o cartão esquerdo com os campos cadastrais e botões de ação CRUD."""
        card_form = ttk.Labelframe(parent, text="  📝 Ficha Cadastral do Aluno  ", padding=(20, 14), bootstyle=PRIMARY)
        card_form.pack(side=LEFT, fill=Y, padx=(0, 18))

        ttk.Label(card_form, text="Nome Completo *", font=("Segoe UI", 9, "bold")).pack(anchor=W, pady=(2, 2))
        self.ent_nome = ttk.Entry(card_form, width=35, font=("Segoe UI", 10))
        self.ent_nome.pack(fill=X, pady=(0, 9))

        ttk.Label(card_form, text="Data de Nascimento *", font=("Segoe UI", 9, "bold")).pack(anchor=W, pady=(2, 2))
        self.cal_nasc = ttk.DateEntry(card_form, width=31, dateformat="%d/%m/%Y", bootstyle=PRIMARY)
        self.cal_nasc.pack(fill=X, pady=(0, 9))

        ttk.Label(card_form, text="CPF *", font=("Segoe UI", 9, "bold")).pack(anchor=W, pady=(2, 2))
        self.ent_cpf = ttk.Entry(card_form, width=35, font=("Segoe UI", 10))
        self.ent_cpf.pack(fill=X, pady=(0, 9))
        # Aplica automaticamente a máscara 000.000.000-00 enquanto o usuário digita
        self.ent_cpf.bind("<KeyRelease>", aplicar_mascara_cpf)

        ttk.Label(card_form, text="Curso Desejado *", font=("Segoe UI", 9, "bold")).pack(anchor=W, pady=(2, 2))
        # Lista suspensa com os mesmos 4 cursos do Portal Web em ordem alfabética
        self.cb_curso = ttk.Combobox(
            card_form,
            width=33,
            font=("Segoe UI", 10),
            values=[
                "Análise e Desenvolvimento de Sistemas",
                "Ciência da Computação",
                "Engenharia de Software",
                "Sistemas de Informação"
            ]
        )
        self.cb_curso.pack(fill=X, pady=(0, 9))

        ttk.Label(card_form, text="E-mail *", font=("Segoe UI", 9, "bold")).pack(anchor=W, pady=(2, 2))
        self.ent_email = ttk.Entry(card_form, width=35, font=("Segoe UI", 10))
        self.ent_email.pack(fill=X, pady=(0, 16))

        # Linha com botões Inserir e Atualizar lado a lado
        frame_btns = ttk.Frame(card_form)
        frame_btns.pack(fill=X)

        ttk.Button(
            frame_btns,
            text="➕ INSERIR",
            command=self.inserir_aluno,
            bootstyle=PRIMARY,
            padding=(10, 10),
            cursor="hand2"
        ).pack(side=LEFT, expand=True, fill=X, padx=(0, 5))

        ttk.Button(
            frame_btns,
            text="🔄 ATUALIZAR",
            command=self.atualizar_aluno,
            bootstyle=(PRIMARY, OUTLINE),
            padding=(10, 10),
            cursor="hand2"
        ).pack(side=LEFT, expand=True, fill=X, padx=(5, 0))

        # Botão de exclusão (muda para vermelho DANGER ao selecionar um aluno na tabela)
        self.btn_excluir = ttk.Button(
            card_form,
            text="🗑️ EXCLUIR DADOS SELECIONADOS",
            command=self.excluir_aluno,
            bootstyle=(SECONDARY, OUTLINE),
            padding=(10, 10),
            cursor="hand2"
        )
        self.btn_excluir.pack(fill=X, pady=(10, 8))

        ttk.Button(
            card_form,
            text="Limpar Campos e Seleção",
            command=self.limpar_campos,
            bootstyle=(LINK, PRIMARY),
            cursor="hand2"
        ).pack()

    def _construir_tabela(self, parent):
        """Constrói a grade de alunos matriculados com busca em tempo real e barras de rolagem."""
        coluna_dir = ttk.Frame(parent)
        coluna_dir.pack(side=RIGHT, fill=BOTH, expand=True)

        card_tab = ttk.Labelframe(coluna_dir, text="  📋 Base de Alunos Matriculados  ", padding=(16, 10), bootstyle=PRIMARY)
        card_tab.pack(fill=BOTH, expand=True)

        # Campo de filtro rápido por nome, CPF ou curso
        barra_busca = ttk.Frame(card_tab)
        barra_busca.pack(fill=X, pady=(0, 8))

        ttk.Label(barra_busca, text="🔍 Pesquisa rápida:", font=("Segoe UI", 9, "bold")).pack(side=LEFT, padx=(0, 8))

        self.ent_busca = ttk.Entry(barra_busca, font=("Segoe UI", 9))
        self.ent_busca.pack(side=LEFT, fill=X, expand=True, ipady=3)
        self.ent_busca.bind("<KeyRelease>", self.filtrar_tabela)

        # Container da Treeview com rolagem vertical e horizontal
        frame_tree = ttk.Frame(card_tab)
        frame_tree.pack(fill=BOTH, expand=True)

        scrollbar_y = ttk.Scrollbar(frame_tree, orient=VERTICAL, bootstyle=ROUND)
        scrollbar_y.pack(side=RIGHT, fill=Y)

        scrollbar_x = ttk.Scrollbar(frame_tree, orient=HORIZONTAL, bootstyle=ROUND)
        scrollbar_x.pack(side=BOTTOM, fill=X)

        colunas = ("ID", "Nome", "Nascimento", "CPF", "Curso", "E-mail")
        self.tree = ttk.Treeview(
            frame_tree,
            columns=colunas,
            show="headings",
            bootstyle=PRIMARY,
            yscrollcommand=scrollbar_y.set,
            xscrollcommand=scrollbar_x.set
        )
        scrollbar_y.config(command=self.tree.yview)
        scrollbar_x.config(command=self.tree.xview)

        for col in colunas:
            self.tree.heading(col, text=col)

        # Larguras fixas por coluna para evitar cortes ou sobreposição de texto
        self.tree.column("ID", width=45, minwidth=45, anchor=CENTER, stretch=False)
        self.tree.column("Nome", width=185, minwidth=150, stretch=False)
        self.tree.column("Nascimento", width=95, minwidth=90, anchor=CENTER, stretch=False)
        self.tree.column("CPF", width=125, minwidth=115, anchor=CENTER, stretch=False)
        self.tree.column("Curso", width=240, minwidth=200, stretch=False)
        self.tree.column("E-mail", width=220, minwidth=180, stretch=True)

        # Alternância de cores (efeito zebra) nas linhas da tabela
        self.tree.tag_configure("par", background="#f8fafc")
        self.tree.tag_configure("impar", background="#ffffff")

        self.tree.pack(fill=BOTH, expand=True)
        self.tree.bind("<<TreeviewSelect>>", self.ao_selecionar)

        # Mensagem exibida quando a tabela está vazia
        self.lbl_vazio = ttk.Label(
            frame_tree,
            text="📋 Nenhum aluno encontrado.\nPreencha a ficha ao lado ou clique em 'Gerar Dados Demo'.",
            font=("Segoe UI", 10),
            bootstyle=SECONDARY,
            justify=CENTER
        )

        # Insere o gráfico de barras abaixo da tabela
        self._construir_grafico(coluna_dir)

    def _construir_grafico(self, parent):
        """Cria o painel inferior do gráfico de distribuição de alunos por curso."""
        frame_graf = ttk.Labelframe(parent, text="  📊 Distribuição de Alunos por Curso  ", padding=(14, 6), bootstyle=INFO)
        frame_graf.pack(fill=X, pady=(10, 0))

        self.canvas_graf = ttk.Canvas(frame_graf, height=112, highlightthickness=0)
        self.canvas_graf.pack(fill=X)

    def atualizar_grafico(self, registros):
        """Desenha barras proporcionais com quantidade e percentual exato de alunos por curso."""
        self.canvas_graf.delete("all")
        cor_texto = "#cbd5e1" if self.tema_escuro else "#475569"
        cor_fundo_trilho = "#334155" if self.tema_escuro else "#e2e8f0"

        if not registros:
            self.canvas_graf.create_text(320, 56, text="Sem dados para exibir no gráfico.", fill=cor_texto, font=("Segoe UI", 9))
            return

        # Agrupa a contagem de alunos por nome de curso
        contagem = {}
        for r in registros:
            curso = str(r[4])
            contagem[curso] = contagem.get(curso, 0) + 1

        total_geral = len(registros)
        max_qtd = max(contagem.values())
        cores = ["#0d6efd", "#0dcaf0", "#198754", "#6610f2"]
        y = 12

        # Renderiza cada barra horizontal proporcional ao maior curso
        for i, (curso, qtd) in enumerate(contagem.items()):
            largura_max = 310
            largura_barra = int((qtd / max_qtd) * largura_max)
            pct = round((qtd / total_geral) * 100, 1)
            cor = cores[i % len(cores)]

            self.canvas_graf.create_text(10, y + 8, text=curso, anchor="w", fill=cor_texto, font=("Segoe UI", 8, "bold"))
            self.canvas_graf.create_rectangle(265, y, 265 + largura_max, y + 15, fill=cor_fundo_trilho, outline="")
            self.canvas_graf.create_rectangle(265, y, 265 + largura_barra, y + 15, fill=cor, outline="")
            self.canvas_graf.create_text(273 + largura_max, y + 8, text=f"{qtd} ({pct}%)", anchor="w", fill=cor, font=("Segoe UI", 8, "bold"))
            y += 24

    def alternar_tela_cheia(self, event=None):
        """Alterna o modo Tela Cheia da janela principal."""
        self.tela_cheia = not self.tela_cheia
        self.root.attributes("-fullscreen", self.tela_cheia)
        if self.tela_cheia:
            self.chk_fullscreen.state(["selected"])
        else:
            self.chk_fullscreen.state(["!selected"])

    def sair_tela_cheia(self, event=None):
        """Sai do modo Tela Cheia ao pressionar a tecla Esc."""
        if self.tela_cheia:
            self.tela_cheia = False
            self.root.attributes("-fullscreen", False)
            self.chk_fullscreen.state(["!selected"])

    def alternar_tema(self):
        """Alterna dinamicamente entre o tema claro ('cosmo') e o tema escuro ('darkly')."""
        self.tema_escuro = not self.tema_escuro
        novo_tema = "darkly" if self.tema_escuro else "cosmo"
        self.root.style.theme_use(novo_tema)
        self._configurar_estilos_customizados()

        # Ajusta as cores zebradas da tabela conforme o tema ativo
        if self.tema_escuro:
            self.tree.tag_configure("par", background="#2b3035")
            self.tree.tag_configure("impar", background="#212529")
        else:
            self.tree.tag_configure("par", background="#f8fafc")
            self.tree.tag_configure("impar", background="#ffffff")

        self.carregar_tabela(filtro=self.ent_busca.get().strip().lower())

    def filtrar_tabela(self, event=None):
        """Dispara a filtragem da tabela conforme o usuário digita no campo de pesquisa."""
        termo = self.ent_busca.get().strip().lower()
        self.carregar_tabela(filtro=termo)

    def abrir_portal_aluno(self):
        """Abre a janela secundária do Portal do Aluno para login e emissão de carteirinha."""
        JanelaPortalAluno(self.root, callback_sucesso=self.carregar_tabela)

    def gerar_dados_demo(self):
        """Insere 6 registros fictícios com CPFs matematicamente válidos para testes rápidos."""
        exemplos = [
            ("Ana Beatriz Souza", "14/03/2003", "52998224725", "Engenharia de Software", "ana.souza@educore.edu.br"),
            ("Lucas Gabriel Mendes", "22/08/2002", "11144477735", "Ciência da Computação", "lucas.mendes@educore.edu.br"),
            ("Mariana Costa Oliveira", "09/11/2004", "71428793860", "Engenharia de Software", "mariana.costa@educore.edu.br"),
            ("Pedro Henrique Lima", "30/01/2001", "85739201844", "Sistemas de Informação", "pedro.lima@educore.edu.br"),
            ("Camila Rocha Ferreira", "17/06/2003", "39053344705", "Análise e Desenvolvimento de Sistemas", "camila.rocha@educore.edu.br"),
            ("Rafael Almeida Santos", "05/12/2002", "48291056890", "Engenharia de Software", "rafael.santos@educore.edu.br"),
        ]
        inseridos = 0
        for nome, nasc, cpf, curso, email in exemplos:
            try:
                aluno_dao.inserir_aluno(nome, nasc, cpf, curso, email, login=cpf, senha="123456")
                inseridos += 1
            except Exception:
                continue
        mostrar_toast(self.root, f"✓ {inseridos} aluno(s) de demonstração adicionados!", tipo="sucesso")
        self.carregar_tabela()

    def inserir_aluno(self):
        """Valida os campos do formulário pelo modelo Aluno e insere no banco SQLite."""
        novo_aluno = Aluno(
            nome=self.ent_nome.get(),
            data_nascimento=self.cal_nasc.entry.get(),
            cpf=self.ent_cpf.get(),
            curso=self.cb_curso.get(),
            email=self.ent_email.get(),
            senha="123456"
        )

        valido, erro = novo_aluno.validar()
        if not valido:
            messagebox.showwarning("Dados Inválidos", erro)
            return

        try:
            aluno_dao.inserir_aluno(*novo_aluno.para_tupla_insercao())
            email_service.enviar_confirmacao_cadastro(novo_aluno.email, novo_aluno.nome, novo_aluno.login, novo_aluno.curso)
            mostrar_toast(self.root, "✓ Aluno matriculado com sucesso!", tipo="sucesso")
            self.limpar_campos()
            self.carregar_tabela()
        except Exception as e:
            messagebox.showerror("Erro ao Cadastrar", f"Verifique se CPF ou E-mail já existem.\nDetalhe: {e}")

    def carregar_tabela(self, filtro=""):
        """Recarrega a tabela, atualiza os 3 cartões KPI e redesenha o gráfico de cursos."""
        for item in self.tree.get_children():
            self.tree.delete(item)

        registros = aluno_dao.listar_alunos()
        exibidos = 0
        cursos_unicos = set()

        for row in registros:
            cursos_unicos.add(row[4])
            cpf_formatado = documento_service.formatar_cpf(row[3])
            # Aplica o filtro de pesquisa caso o usuário tenha digitado algum termo
            if (
                filtro
                and filtro not in str(row[1]).lower()
                and filtro not in str(row[3]).lower()
                and filtro not in cpf_formatado.lower()
                and filtro not in str(row[4]).lower()
            ):
                continue
            tag_linha = "par" if exibidos % 2 == 0 else "impar"
            valores_exibicao = (row[0], row[1], row[2], cpf_formatado, row[4], row[5])
            self.tree.insert("", END, values=valores_exibicao, tags=(tag_linha,))
            exibidos += 1

        # Atualiza os indicadores estatísticos no topo da tela
        self.lbl_kpi_total.config(text=str(len(registros)))
        self.lbl_kpi_cursos.config(text=str(len(cursos_unicos)))
        if registros:
            self.lbl_kpi_ultimo.config(text=str(registros[-1][1])[:24])
        else:
            self.lbl_kpi_ultimo.config(text="Nenhum registro")

        self.atualizar_grafico(registros)

        # Exibe ou oculta o aviso de tabela vazia
        if exibidos == 0:
            self.lbl_vazio.place(relx=0.5, rely=0.52, anchor=CENTER)
        else:
            self.lbl_vazio.place_forget()

    def ao_selecionar(self, event):
        """Carrega os dados da linha selecionada no formulário e destaca o botão Excluir em vermelho."""
        selecionado = self.tree.focus()
        if not selecionado:
            return
        valores = self.tree.item(selecionado, "values")
        self.id_selecionado = valores[0]

        self.ent_nome.delete(0, END)
        self.ent_nome.insert(0, valores[1])

        self.cal_nasc.entry.delete(0, END)
        self.cal_nasc.entry.insert(0, valores[2])

        self.ent_cpf.delete(0, END)
        self.ent_cpf.insert(0, documento_service.formatar_cpf(valores[3]))

        self.cb_curso.set(valores[4])

        self.ent_email.delete(0, END)
        self.ent_email.insert(0, valores[5])

        self.btn_excluir.config(bootstyle=DANGER)

    def atualizar_aluno(self):
        """Salva no banco de dados as alterações feitas no registro selecionado."""
        if not self.id_selecionado:
            messagebox.showwarning("Aviso", "Selecione um aluno na tabela para atualizar.")
            return
        cpf_limpo = Aluno.limpar_cpf(self.ent_cpf.get())
        aluno_dao.atualizar_aluno(
            self.id_selecionado,
            self.ent_nome.get().strip(),
            self.cal_nasc.entry.get().strip(),
            cpf_limpo,
            self.cb_curso.get().strip(),
            self.ent_email.get().strip()
        )
        mostrar_toast(self.root, "✓ Dados do aluno atualizados!", tipo="info")
        self.limpar_campos()
        self.carregar_tabela()

    def excluir_aluno(self):
        """Exclui definitivamente o aluno selecionado após confirmação do operador."""
        if not self.id_selecionado:
            messagebox.showwarning("Aviso", "Selecione um aluno na tabela para habilitar a exclusão.")
            return
        if messagebox.askyesno("Confirmar Exclusão", "Deseja realmente excluir os dados deste aluno?"):
            aluno_dao.deletar_aluno(self.id_selecionado)
            mostrar_toast(self.root, "Registro removido do sistema.", tipo="erro")
            self.limpar_campos()
            self.carregar_tabela()

    def gerar_pdf(self):
        """Abre diálogo de salvamento e exporta a base completa em PDF."""
        caminho = fd.asksaveasfilename(defaultextension=".pdf", filetypes=[("Arquivo PDF", "*.pdf")], initialfile="relatorio_alunos.pdf")
        if caminho:
            documento_service.exportar_pdf(caminho)
            mostrar_toast(self.root, "✓ Relatório PDF exportado!", tipo="info")

    def gerar_docx(self):
        """Abre diálogo de salvamento e exporta a base completa em Word (.docx)."""
        caminho = fd.asksaveasfilename(defaultextension=".docx", filetypes=[("Documento Word", "*.docx")], initialfile="relatorio_alunos.docx")
        if caminho:
            documento_service.exportar_docx(caminho)
            mostrar_toast(self.root, "✓ Relatório Word (DOCX) exportado!", tipo="info")

    def gerar_csv(self):
        """Abre diálogo de salvamento e exporta a base completa em CSV."""
        caminho = fd.asksaveasfilename(defaultextension=".csv", filetypes=[("Planilha CSV", "*.csv")], initialfile="relatorio_alunos.csv")
        if caminho:
            documento_service.exportar_csv(caminho)
            mostrar_toast(self.root, "✓ Planilha CSV exportada!", tipo="info")

    def gerar_xlsx(self):
        """Abre diálogo de salvamento e exporta a base completa em Excel (.xlsx)."""
        caminho = fd.asksaveasfilename(defaultextension=".xlsx", filetypes=[("Planilha Excel", "*.xlsx")], initialfile="relatorio_alunos.xlsx")
        if caminho:
            documento_service.exportar_xlsx(caminho)
            mostrar_toast(self.root, "✓ Planilha Excel (XLSX) exportada!", tipo="info")

    def gerar_xml(self):
        """Abre diálogo de salvamento e exporta a base completa em XML."""
        caminho = fd.asksaveasfilename(defaultextension=".xml", filetypes=[("Arquivo XML", "*.xml")], initialfile="relatorio_alunos.xml")
        if caminho:
            documento_service.exportar_xml(caminho)
            mostrar_toast(self.root, "✓ Arquivo XML exportado!", tipo="info")

    def limpar_campos(self):
        """Limpa os campos da ficha cadastral e restaura o botão Excluir para o estilo neutro."""
        self.id_selecionado = None
        self.ent_nome.delete(0, END)
        self.ent_cpf.delete(0, END)
        self.cb_curso.set("")
        self.ent_email.delete(0, END)
        self.btn_excluir.config(bootstyle=(SECONDARY, OUTLINE))

    def _sincronizar_automaticamente(self):
        """Verifica a cada 3 segundos se houve novas inscrições via Portal Web e atualiza a tela."""
        if not self.ent_busca.get().strip() and not self.id_selecionado:
            total_atual = len(self.tree.get_children())
            registros = aluno_dao.listar_alunos()
            if len(registros) != total_atual:
                self.carregar_tabela()
        # Agenda a próxima verificação automática para daqui a 3000ms (3 segundos)
        self.root.after(3000, self._sincronizar_automaticamente)