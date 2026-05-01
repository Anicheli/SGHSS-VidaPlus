🏥 VidaPlus SGHSS - Sistema de Gestão Hospitalar

O **VidaPlus** é uma aplicação web desenvolvida em Python e Flask, projetada para centralizar a gestão de unidades de saúde, médicos, pacientes e atendimentos clínicos. O sistema permite desde o agendamento de consultas (presenciais ou teleconsultas) até a emissão de prescrições médicas e atestados em formato PDF.

🚀 Funcionalidades

🔐 Segurança e Acesso
- **Autenticação de Usuários:** Sistema de login com criptografia de senha (Werkzeug Security).
- **Níveis de Acesso:** Diferenciação entre usuários comuns (médicos/atendentes) e Administradores.
- **Auditoria:** Registro de logs de ações críticas.

🏥 Gestão Administrativa (Exclusivo Admin)
- **Unidades Hospitalares:** Cadastro e remoção de hospitais/clínicas.
- **Relatórios:** Visualização de logs do sistema.

🩺 Módulo Clínico
- **Médicos:** Cadastro completo com CRM, especialidade e agenda.
- **Pacientes:** Gestão de pacientes vinculados a unidades hospitalares específicas.
- **Atendimentos:** 
    - Agendamento de consultas futuras.
    - Teleconsulta integrada com geração de link automático (Jitsi Meet).
    - Tela de consultório dedicada para evolução clínica e prescrição.

📄 Documentação Médica
- **Emissão de PDF:** Geração automática de receituários e atestados médicos para download.

🛠️ Tecnologias Utilizadas

- **Linguagem:** Python
- **Framework Web:** Flask
- **Banco de Dados:** SQLite3 (Persistência local)
- **Frontend:** HTML5, Jinja2 e Bootstrap 5 (Design Responsivo)
- **Geração de Documentos:** FPDF
- **Segurança:** Werkzeug (Password Hashing)

📦 Como rodar o projeto

1. **Clonar o repositório:**
   ```bash
   git clone [https://github.com/seu-usuario/vidaplus-sghss.git](https://github.com/seu-usuario/vidaplus-sghss.git)
   cd vidaplus-sghss
Instalar as dependências:
O projeto utiliza bibliotecas padrão do Python e o Flask. Recomenda-se o uso de um ambiente virtual:

Bash
pip install flask fpdf
Iniciar o banco de dados:
O banco de dados é inicializado automaticamente ao rodar o aplicativo pela primeira vez.



Executar a aplicação:

Bash
python app.py
Acessar o sistema:
Abra o navegador e acesse: http://127.0.0.1:5000



🔑 Credenciais de Acesso (Padrão)
Para acessar o painel administrativo na primeira execução:

E-mail: admin@vidaplus.com

Senha: admin123



📁 Estrutura do Projeto
Plaintext
├── app.py              # Arquivo principal (Rotas e Lógica de Negócio)
├── database.db         # Banco de Dados SQLite (Gerado automaticamente)
├── logs.txt            # Arquivo de auditoria do sistema
└── templates/          # Arquivos HTML (Jinja2)
    ├── base.html       # Template pai (Menu e Header)
    ├── login.html      # Tela de autenticação
    ├── index.html      # Dashboard inicial
    ├── pacientes.html  # Gestão de pacientes
    ├── medicos.html    # Gestão de corpo clínico
    ├── atendimentos.html # Agenda e listagem de consultas
    ├── prescrever.html # Tela de consultório médico
    └── relatorios.html # Painel administrativo (Unidades e Logs)


Projeto desenvolvido para fins acadêmicos - 2026