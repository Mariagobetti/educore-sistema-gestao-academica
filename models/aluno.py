import re  # Importa biblioteca de expressões regulares para validar formato de e-mail e limpar CPF

class Aluno:
    # Método construtor que define os atributos obrigatórios e opcionais de um aluno
    def __init__(self, nome: str, data_nascimento: str, cpf: str, curso: str, email: str, login: str = "", senha: str = "", id_aluno: int = None):
        self.id = id_aluno                                # ID único no banco (None antes de salvar)
        self.nome = nome.strip()                          # Remove espaços extras nas pontas do nome
        self.data_nascimento = data_nascimento.strip()    # Data formatada (dd/mm/aaaa)
        self.cpf = self.limpar_cpf(cpf)                   # Armazena apenas os 11 números do CPF
        self.curso = curso.strip()                        # Curso escolhido pelo aluno
        self.email = email.strip().lower()                # E-mail padronizado em letras minúsculas
        self.login = login.strip() if login else self.cpf # Usa o CPF como login caso não seja informado
        self.senha = senha.strip()                        # Senha em texto antes de virar hash no DAO

    @staticmethod
    def limpar_cpf(cpf: str) -> str:
        # Remove pontos, traços ou espaços do CPF, mantendo apenas os dígitos numéricos
        return re.sub(r"\D", "", str(cpf))

    @staticmethod
    def validar_cpf_matematico(cpf: str) -> bool:
        # Verifica se possui 11 dígitos e se não é uma sequência repetida (ex.: 111.111.111-11)
        if len(cpf) != 11 or cpf == cpf[0] * 11:
            return False

        # Calcula o primeiro dígito verificador (10º dígito)
        soma1 = sum(int(cpf[i]) * (10 - i) for i in range(9))
        digito1 = (soma1 * 10 % 11) % 10

        # Calcula o segundo dígito verificador (11º dígito)
        soma2 = sum(int(cpf[i]) * (11 - i) for i in range(10))
        digito2 = (soma2 * 10 % 11) % 10

        return int(cpf[9]) == digito1 and int(cpf[10]) == digito2

    def validar(self) -> tuple[bool, str]:
        # Verifica se o nome tem pelo menos 3 caracteres
        if not self.nome or len(self.nome) < 3:
            return False, "O nome completo deve ter pelo menos 3 caracteres."

        # Verifica a validade matemática dos 11 dígitos do CPF
        if not self.validar_cpf_matematico(self.cpf):
            return False, "CPF inválido. Verifique os 11 dígitos informados."

        # Valida o formato básico do e-mail (texto@dominio.com)
        padrao_email = r"^[\w\.-]+@[\w\.-]+\.\w+$"
        if not re.match(padrao_email, self.email):
            return False, "E-mail inválido. Verifique o formato (ex.: aluno@dominio.com)."

        # Garante que um curso foi selecionado
        if not self.curso:
            return False, "Selecione um curso desejado."

        return True, ""

    def para_tupla_insercao(self) -> tuple:
        # Organiza os dados na ordem exata esperada pela função inserir_aluno do DAO
        return (self.nome, self.data_nascimento, self.cpf, self.curso, self.email, self.login, self.senha)