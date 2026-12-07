import ttkbootstrap as ttk  # Importa o framework visual moderno baseado em Bootstrap
from data_base.conexao import criar_tabelas  # Inicializa o banco de dados SQLite
from views.tela_principal import SistemaCadastroApp  # Importa a tela principal modernizada
from views.animacoes import SplashScreen, aplicar_fade_in  # Importa as animações visuais

def iniciar_sistema_principal():
    # Exibe a janela principal com opacidade zero e inicia a transição suave (Fade-in)
    janela.deiconify()
    janela.attributes("-alpha", 0.0)
    SistemaCadastroApp(janela)
    aplicar_fade_in(janela)

if __name__ == "__main__":
    criar_tabelas()
    # Cria a janela raiz usando o tema 'cosmo' (fundo claro, azul corporativo e elementos modernos)
    janela = ttk.Window(themename="cosmo")
    janela.withdraw()  # Oculta a janela principal enquanto a Splash Screen carrega

    # Exibe a barra de progresso animada e abre o sistema ao concluir
    SplashScreen(janela, ao_finalizar=iniciar_sistema_principal)
    janela.mainloop()