import ttkbootstrap as ttk  # Importa o framework visual moderno baseado em Bootstrap
from ttkbootstrap.constants import *  # Importa constantes de estilo (PRIMARY, SUCCESS, INFO, etc.)
from tkinter import messagebox, filedialog as fd  # Importa diálogos nativos de validação e salvamento
from data_base import aluno_dao  # Importa operações de autenticação e inserção no SQLite
from models.aluno import Aluno  # Importa o modelo de validação de CPF e e-mail
from services import email_service, documento_service  # Importa serviços de e-mail e comprovante PDF
from views.animacoes import mostrar_toast  # Importa a notificação flutuante animada

def aplicar_mascara_cpf(event):
    # Formata o texto digitado em tempo real no padrão 000.000.000-00
    widget = event.widget
    numeros = "".join(filter(str.isdigit, widget.get()))[:11]
    formatado = ""
    if len(numeros) > 0:
        formatado = numeros[:3]
    if len(numeros) >= 4:
        formatado += "." + numeros[3:6]
    if len(numeros) >= 7:
        formatado += "." + numeros[6:9]
    if len(numeros) >= 10:
        formatado += "-" + numeros[9:11]
    widget.delete(0, END)
    widget.insert(0, formatado)


class CarteirinhaDigitalWindow(ttk.Toplevel):
    # Janela exclusiva exibida após o aluno autenticar login e senha com sucesso
    def __init__(self, master, aluno: tuple):
        super().__init__(master)
        self.aluno = aluno
        self.title("Carteirinha Estudantil Digital  |  EduCore")
        self.geometry("460x420")
        self.resizable(False, False)
        self.grab_set()

        # Cabeçalho azul escuro institucional
        topo = ttk.Frame(self, padding=(22, 16), bootstyle=PRIMARY)
        topo.pack(fill=X)

        ttk.Label(topo, text="🎓 CARTEIRINHA ESTUDANTIL", font=("Segoe UI", 13, "bold"), bootstyle=(INVERSE, PRIMARY)).pack(anchor=W)
        ttk.Label(topo, text="Identificação Acadêmica Digital  •  Situação: ATIVO", font=("Segoe UI", 8), bootstyle=(INVERSE, PRIMARY)).pack(anchor=W)

        # Cartão com os dados do estudante
        card = ttk.Labelframe(self, text="  Dados da Matrícula  ", padding=(20, 14), bootstyle=PRIMARY)
        card.pack(fill=BOTH, expand=True, padx=20, pady=16)

        ttk.Label(card, text=f"RA / Matrícula: #{int(aluno[0]):05d}", font=("Segoe UI", 10, "bold"), bootstyle=PRIMARY).pack(anchor=W, pady=(0, 6))
        ttk.Label(card, text=f"Aluno(a): {aluno[1]}", font=("Segoe UI", 10, "bold")).pack(anchor=W, pady=(0, 4))
        ttk.Label(card, text=f"Curso: {aluno[4]}", font=("Segoe UI", 9)).pack(anchor=W, pady=(0, 4))
        ttk.Label(card, text=f"CPF: {aluno[3]}", font=("Segoe UI", 9)).pack(anchor=W, pady=(0, 4))
        ttk.Label(card, text=f"Nascimento: {aluno[2]}", font=("Segoe UI", 9)).pack(anchor=W, pady=(0, 4))
        ttk.Label(card, text=f"E-mail: {aluno[5]}", font=("Segoe UI", 9)).pack(anchor=W, pady=(0, 14))

        # Botão para baixar o comprovante individual em PDF
        ttk.Button(
            card,
            text="📄 Baixar Comprovante de Matrícula (PDF)",
            command=self.baixar_comprovante,
            bootstyle=SUCCESS,
            padding=(12, 9),
            cursor="hand2"
        ).pack(fill=X)

    def baixar_comprovante(self):
        caminho = fd.asksaveasfilename(
            defaultextension=".pdf",
            filetypes=[("Arquivo PDF", "*.pdf")],
            initialfile=f"comprovante_matricula_{self.aluno[0]}.pdf",
            parent=self
        )
        if caminho:
            documento_service.exportar_comprovante_individual(caminho, self.aluno)
            messagebox.showinfo("Sucesso", "Comprovante de matrícula salvo em PDF!", parent=self)


class JanelaPortalAluno(ttk.Toplevel):
    def __init__(self, master, callback_sucesso=None):
        super().__init__(master)
        self.title("Portal do Aluno  |  Acesso e Autocadastro")
        self.geometry("480x580")
        self.resizable(False, False)
        self.callback_sucesso = callback_sucesso
        self.grab_set()

        self._construir_cabecalho()
        self._construir_abas()

    def _construir_cabecalho(self):
        header = ttk.Frame(self, padding=(25, 16))
        header.pack(fill=X)

        ttk.Label(header, text="PORTAL DO ESTUDANTE", font=("Segoe UI", 14, "bold"), bootstyle=PRIMARY).pack(anchor=W)
        ttk.Label(header, text="Acesse sua carteirinha digital ou realize sua matrícula online", font=("Segoe UI", 8), bootstyle=SECONDARY).pack(anchor=W)
        ttk.Separator(self, orient=HORIZONTAL).pack(fill=X)

    def _construir_abas(self):
        container = ttk.Frame(self, padding=20)
        container.pack(fill=BOTH, expand=True)

        self.notebook = ttk.Notebook(container, bootstyle=PRIMARY)
        self.notebook.pack(fill=BOTH, expand=True)

        aba_login = ttk.Frame(self.notebook, padding=20)
        aba_cadastro = ttk.Frame(self.notebook, padding=18)

        self.notebook.add(aba_login, text="   Entrar no Portal   ")
        self.notebook.add(aba_cadastro, text="   Autocadastro de Aluno   ")

        self._montar_aba_login(aba_login)
        self._montar_aba_autocadastro(aba_cadastro)

    def _montar_aba_login(self, parent):
        ttk.Label(parent, text="Acesso Restrito ao Aluno", font=("Segoe UI", 11, "bold")).pack(anchor=W, pady=(5, 2))
        ttk.Label(parent, text="Informe seu login (ou CPF) e sua senha cadastrada.", font=("Segoe UI", 8), bootstyle=SECONDARY).pack(anchor=W, pady=(0, 18))

        ttk.Label(parent, text="Login ou CPF *", font=("Segoe UI", 9, "bold")).pack(anchor=W, pady=(0, 3))
        self.ent_login = ttk.Entry(parent, font=("Segoe UI", 10))
        self.ent_login.pack(fill=X, pady=(0, 14))

        ttk.Label(parent, text="Senha *", font=("Segoe UI", 9, "bold")).pack(anchor=W, pady=(0, 3))
        self.ent_senha = ttk.Entry(parent, show="•", font=("Segoe UI", 10))
        self.ent_senha.pack(fill=X, pady=(0, 22))

        ttk.Button(parent, text="ACESSAR CARTEIRINHA DIGITAL", command=self.realizar_login, bootstyle=PRIMARY, padding=(12, 10), cursor="hand2").pack(fill=X)

    def _montar_aba_autocadastro(self, parent):
        ttk.Label(parent, text="Nome Completo *", font=("Segoe UI", 9, "bold")).pack(anchor=W, pady=(0, 2))
        self.cad_nome = ttk.Entry(parent, font=("Segoe UI", 10))
        self.cad_nome.pack(fill=X, pady=(0, 8))

        linha_dupla = ttk.Frame(parent)
        linha_dupla.pack(fill=X, pady=(0, 8))

        col_esq = ttk.Frame(linha_dupla)
        col_esq.pack(side=LEFT, expand=True, fill=X, padx=(0, 6))
        ttk.Label(col_esq, text="Data Nascimento *", font=("Segoe UI", 9, "bold")).pack(anchor=W, pady=(0, 2))
        self.cad_nasc = ttk.DateEntry(col_esq, width=14, dateformat="%d/%m/%Y", bootstyle=PRIMARY)
        self.cad_nasc.pack(fill=X)

        col_dir = ttk.Frame(linha_dupla)
        col_dir.pack(side=RIGHT, expand=True, fill=X, padx=(6, 0))
        ttk.Label(col_dir, text="CPF *", font=("Segoe UI", 9, "bold")).pack(anchor=W, pady=(0, 2))
        self.cad_cpf = ttk.Entry(col_dir, font=("Segoe UI", 10))
        self.cad_cpf.pack(fill=X)
        self.cad_cpf.bind("<KeyRelease>", aplicar_mascara_cpf)

        ttk.Label(parent, text="Curso Desejado *", font=("Segoe UI", 9, "bold")).pack(anchor=W, pady=(0, 2))
        self.cad_curso = ttk.Combobox(
            parent,
            font=("Segoe UI", 10),
            values=["Engenharia de Software", "Ciência da Computação", "Sistemas de Informação", "Análise e Desenvolvimento de Sistemas"]
        )
        self.cad_curso.pack(fill=X, pady=(0, 8))

        ttk.Label(parent, text="E-mail Institucional / Pessoal *", font=("Segoe UI", 9, "bold")).pack(anchor=W, pady=(0, 2))
        self.cad_email = ttk.Entry(parent, font=("Segoe UI", 10))
        self.cad_email.pack(fill=X, pady=(0, 8))

        linha_cred = ttk.Frame(parent)
        linha_cred.pack(fill=X, pady=(0, 16))

        cred_esq = ttk.Frame(linha_cred)
        cred_esq.pack(side=LEFT, expand=True, fill=X, padx=(0, 6))
        ttk.Label(cred_esq, text="Usuário (Login)", font=("Segoe UI", 9, "bold")).pack(anchor=W, pady=(0, 2))
        self.cad_login = ttk.Entry(cred_esq, font=("Segoe UI", 10))
        self.cad_login.pack(fill=X)

        cred_dir = ttk.Frame(linha_cred)
        cred_dir.pack(side=RIGHT, expand=True, fill=X, padx=(6, 0))
        ttk.Label(cred_dir, text="Crie uma Senha *", font=("Segoe UI", 9, "bold")).pack(anchor=W, pady=(0, 2))
        self.cad_senha = ttk.Entry(cred_dir, show="•", font=("Segoe UI", 10))
        self.cad_senha.pack(fill=X)

        ttk.Button(parent, text="CONCLUIR AUTOCADASTRO", command=self.realizar_autocadastro, bootstyle=PRIMARY, padding=(12, 10), cursor="hand2").pack(fill=X)

    def realizar_login(self):
        login_raw = self.ent_login.get().strip()
        login_limpo = Aluno.limpar_cpf(login_raw) if any(c.isdigit() for c in login_raw) and "." in login_raw else login_raw
        senha = self.ent_senha.get().strip()

        if not login_limpo or not senha:
            messagebox.showwarning("Campos Vazios", "Preencha seu login e senha para entrar.", parent=self)
            return

        aluno = aluno_dao.autenticar_aluno(login_limpo, senha)
        if aluno:
            master_ref = self.master
            self.destroy()
            CarteirinhaDigitalWindow(master_ref, aluno)
        else:
            messagebox.showerror("Falha no Login", "Login ou senha incorretos.", parent=self)

    def realizar_autocadastro(self):
        novo_aluno = Aluno(
            nome=self.cad_nome.get(),
            data_nascimento=self.cad_nasc.entry.get(),
            cpf=self.cad_cpf.get(),
            curso=self.cad_curso.get(),
            email=self.cad_email.get(),
            login=self.cad_login.get(),
            senha=self.cad_senha.get()
        )

        if not novo_aluno.senha or len(novo_aluno.senha) < 4:
            messagebox.showwarning("Senha Curta", "Crie uma senha com pelo menos 4 caracteres.", parent=self)
            return

        valido, erro = novo_aluno.validar()
        if not valido:
            messagebox.showwarning("Dados Inválidos", erro, parent=self)
            return

        try:
            aluno_dao.inserir_aluno(*novo_aluno.para_tupla_insercao())
            email_service.enviar_confirmacao_cadastro(novo_aluno.email, novo_aluno.nome, novo_aluno.login, novo_aluno.curso)
            if self.callback_sucesso:
                self.callback_sucesso()
            mostrar_toast(self.master, "✓ Autocadastro concluído! E-mail enviado.", tipo="sucesso")
            self.destroy()
        except Exception as e:
            messagebox.showerror("Erro no Cadastro", f"CPF ou E-mail já cadastrado no sistema.\nDetalhe: {e}", parent=self)