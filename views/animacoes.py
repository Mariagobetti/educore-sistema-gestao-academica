from tkinter import *  # Importa componentes gráficos base do Tkinter

class SplashScreen(Toplevel):
    # Tela de carregamento animada exibida antes de abrir o sistema principal
    def __init__(self, master, ao_finalizar):
        super().__init__(master)
        self.ao_finalizar = ao_finalizar
        self.overrideredirect(True)  # Remove a barra de título padrão do Windows

        # Centraliza a Splash Screen no meio do monitor
        largura, altura = 440, 230
        x = (self.winfo_screenwidth() // 2) - (largura // 2)
        y = (self.winfo_screenheight() // 2) - (altura // 2)
        self.geometry(f"{largura}x{altura}+{x}+{y}")
        self.configure(bg="#0d6efd")  # Fundo azul corporativo

        # Painel interno branco com margem de 2px formando uma borda azul
        card = Frame(self, bg="#ffffff")
        card.pack(fill=BOTH, expand=True, padx=2, pady=2)

        Label(
            card, text="GESTÃO ACADÊMICA",
            font=("Segoe UI", 16, "bold"), bg="#ffffff", fg="#0d6efd"
        ).pack(pady=(38, 4))

        Label(
            card, text="Sistema Corporativo de Cadastro de Alunos",
            font=("Segoe UI", 9), bg="#ffffff", fg="#64748b"
        ).pack()

        # Texto dinâmico que muda conforme o carregamento avança
        self.lbl_etapa = Label(
            card, text="Inicializando módulos...",
            font=("Segoe UI", 8, "bold"), bg="#ffffff", fg="#475569"
        )
        self.lbl_etapa.pack(pady=(28, 6))

        # Trilha cinza da barra de progresso
        trilha = Frame(card, bg="#e2e8f0", width=320, height=8)
        trilha.pack()
        trilha.pack_propagate(False)

        # Barra azul que cresce animadamente dentro da trilha
        self.barra = Frame(trilha, bg="#0d6efd", width=0, height=8)
        self.barra.pack(side=LEFT)

        self.progresso = 0
        self._animar_barra()

    def _animar_barra(self):
        # Avança a barra de progresso em passos suaves a cada 18 milissegundos
        if self.progresso < 320:
            self.progresso += 8
            self.barra.config(width=self.progresso)

            if self.progresso == 80:
                self.lbl_etapa.config(text="Conectando ao banco de dados SQLite...")
            elif self.progresso == 184:
                self.lbl_etapa.config(text="Carregando portal do aluno e relatórios...")
            elif self.progresso == 272:
                self.lbl_etapa.config(text="Pronto! Abrindo painel...")

            self.after(18, self._animar_barra)
        else:
            # Ao concluir 100%, fecha a splash e chama a tela principal
            self.destroy()
            self.ao_finalizar()


def aplicar_fade_in(janela, alpha=0.0):
    # Faz a janela surgir suavemente aumentando a opacidade de 0% até 100%
    if alpha < 1.0:
        alpha = round(alpha + 0.08, 2)
        janela.attributes("-alpha", alpha)
        janela.after(20, lambda: aplicar_fade_in(janela, alpha))


def mostrar_toast(janela, mensagem: str, tipo="sucesso"):
    # Exibe uma notificação moderna flutuante no canto superior direito da janela
    cores = {
        "sucesso": "#198754",  # Verde esmeralda
        "info": "#0d6efd",     # Azul corporativo
        "erro": "#dc3545"      # Vermelho alerta
    }
    cor_fundo = cores.get(tipo, "#0d6efd")

    # Cria o cartão flutuante dentro da janela principal
    toast = Frame(janela, bg=cor_fundo, padx=16, pady=10)
    Label(
        toast, text=mensagem, bg=cor_fundo, fg="#ffffff",
        font=("Segoe UI", 9, "bold")
    ).pack()

    # Animação de entrada deslizando da direita para a esquerda
    largura_janela = janela.winfo_width()
    pos_x_inicial = largura_janela + 10
    pos_x_final = largura_janela - 330

    def deslizar_entrada(x_atual):
        if x_atual > pos_x_final:
            toast.place(x=x_atual, y=82)
            janela.after(10, lambda: deslizar_entrada(x_atual - 18))
        else:
            toast.place(x=pos_x_final, y=82)
            # Aguarda 2,8 segundos e inicia a saída suave
            janela.after(2800, lambda: deslizar_saida(pos_x_final))

    def deslizar_saida(x_atual):
        if x_atual < largura_janela + 20:
            toast.place(x=x_atual, y=82)
            janela.after(10, lambda: deslizar_saida(x_atual + 20))
        else:
            toast.destroy()

    deslizar_entrada(pos_x_inicial)