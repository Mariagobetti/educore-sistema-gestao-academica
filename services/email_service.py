from datetime import datetime  # Importa data e hora para registrar o log do envio simulado

# Modo Simulação ativado: ideal para demonstração e portfólio no GitHub sem expor senhas reais
MODO_SIMULACAO = True

def enviar_confirmacao_cadastro(destinatario: str, nome: str, login: str, curso: str) -> bool:
    # Monta o texto do e-mail que seria enviado ao aluno
    conteudo_email = (
        f"==================================================\n"
        f"DATA/HORA: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}\n"
        f"PARA: {destinatario}\n"
        f"ASSUNTO: Confirmação de Autocadastro - Portal do Aluno\n"
        f"--------------------------------------------------\n"
        f"Olá, {nome}!\n\n"
        f"Seu autocadastro no curso '{curso}' foi realizado com sucesso.\n"
        f"Seu login de acesso é: {login}\n\n"
        f"Você já pode acessar o portal utilizando seu login e senha cadastrados.\n"
        f"==================================================\n\n"
    )

    if MODO_SIMULACAO:
        # Exibe o e-mail simulado no terminal do VS Code para comprovar o disparo
        print("\n[SIMULAÇÃO DE E-MAIL ENVIADO COM SUCESSO]")
        print(conteudo_email)
        return True

    return False