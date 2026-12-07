# 🎓 EduCore — Sistema Corporativo de Gestão e Cadastro Acadêmico

Plataforma full-stack desenvolvida em **Python** que integra um **Portal Web de Vestibular e Autocadastro (Flask)** a uma **Aplicação Administrativa Desktop (Tkinter)**, compartilhando banco de dados relacional **SQLite** e ambiente conteinerizado com **Docker**.

## 🚀 Funcionalidades Principais

- **Portal Web de Matrículas (Flask):** Interface responsiva para consulta de cursos de graduação e inscrição online de candidatos, com máscaras de validação e integração direta com a base acadêmica.
- **Gestão Administrativa Desktop (CRUD):** Painel em Tkinter para cadastro, consulta, atualização e exclusão de alunos (Nome, Data de Nascimento, CPF, Curso e E-mail) com confirmação de segurança.
- **Automação de E-mails (SMTP):** Envio automático de confirmação de inscrição e boas-vindas ao aluno após o cadastro.
- **Importação e Relatórios:** Leitura em lote de planilhas `.csv` e `.xlsx` (Excel) e exportação de relatórios formatados em `.pdf` e `.docx` (Word).
- **Ambiente Conteinerizado:** Configuração pronta com `Dockerfile` e `docker-compose.yml` para execução isolada das camadas Web e Desktop.

## 🛠️ Tecnologias Utilizadas

- **Linguagem:** Python 3
- **Web:** Flask, HTML5, CSS3, JavaScript
- **Desktop:** Tkinter
- **Banco de Dados:** SQLite3
- **Automação & Documentos:** Pandas / OpenPyXL, ReportLab / Python-Docx, SMTPLib
- **Infraestrutura:** Docker & Docker Compose

## 📂 Estrutura do Projeto

```text
Projeto_Sistema_Cadastro/
├── assets/                  # Ícones da interface e recursos visuais
├── data_base/               # Conexão SQLite (conexao.py) e operações SQL (aluno_dao.py)
├── services/                # Envio de e-mails (email_service.py) e geração de arquivos (documento_service.py)
├── views/                   # Telas gráficas desktop (tela_principal.py, tela_login.py) e tema visual
├── web/                     # Aplicação Web Flask (app.py, templates/ e static/)
├── Dockerfile.desktop       # Imagem Docker para a aplicação desktop
├── Dockerfile.web           # Imagem Docker para o portal web
├── docker-compose.yml       # Orquestração dos serviços
├── main.py                  # Ponto de entrada da aplicação desktop
├── requirements.txt         # Dependências do projeto
└── README.md                # Documentação geral