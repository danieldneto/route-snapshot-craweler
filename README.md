# 📸 Route Snapshot Crawler

![Python](https://img.shields.io/badge/Python-3.9%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Playwright](https://img.shields.io/badge/Playwright-Chromium-2EAD33?style=for-the-badge&logo=playwright&logoColor=white)
![Status](https://img.shields.io/badge/Uso-Automa%C3%A7%C3%A3o%20Web-6366F1?style=for-the-badge)

Um utilitário em **Python + Playwright** para navegar automaticamente por uma lista de rotas de um sistema web autenticado e salvar o **HTML renderizado (DOM completo)** e o **screenshot de página inteira** de cada tela — ideal para documentar sistemas legados, auditar interfaces ou servir de referência visual/estrutural em migrações de front-end (ex.: React).

---

## ✨ Funcionalidades

- 🔐 **Login manual com sessão persistente** — abre o Chromium visível para você fazer login normalmente (suporta 2FA, captcha ou SSO) e mantém cookies/sessão salvos em `perfil_sessao/`.
- 🖼️ **Captura visual completa (`preview.png`)** — tira screenshot `full_page` em resolução `1440x900` de cada rota.
- 🧩 **DOM totalmente renderizado (`index.html`)** — aguarda `networkidle` e o término de renderizações em JavaScript antes de salvar o HTML final.
- 📁 **Organização automática** — cria uma subpasta numerada e sanitizada para cada URL dentro de `capturas/` (ex.: `001_dashboard/`, `002_pedidos/`).
- 📝 **Configuração simples via texto** — basta listar as URLs em `rotas.txt` (suporta linhas em branco e comentários com `#`).

---

## 🚀 Como Iniciar

### Pré-requisitos

- **Python 3.9+** instalado.

### Passo a passo

1. **Clone o repositório:**
   ```bash
   git clone https://github.com/danieldneto/route-snapshot-crawler.git
   cd route-snapshot-crawler
   ```

2. **(Opcional, recomendado) Crie e ative um ambiente virtual:**
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate  # macOS / Linux
   # .venv\Scripts\activate   # Windows
   ```

3. **Instale as dependências e o navegador Chromium do Playwright:**
   ```bash
   pip install -r requirements.txt
   playwright install chromium
   ```

4. **Crie seu arquivo `rotas.txt` a partir do modelo:**
   ```bash
   cp rotas.example.txt rotas.txt
   ```
   Edite `rotas.txt` seguindo a regra:
   - **1ª linha válida:** URL da tela de login.
   - **Demais linhas:** URLs das telas que deseja capturar.
   - Linhas vazias e linhas iniciadas com `#` são ignoradas.

5. **Execute o crawler:**
   ```bash
   python3 capturar.py
   ```

6. **Faça o login e inicie a captura:**
   - Uma janela do Chromium será aberta na tela de login.
   - Faça o login manualmente no sistema.
   - Volte ao terminal e pressione **`ENTER`** para iniciar a captura automática de todas as rotas.

---

## 🧠 Como Funciona

```mermaid
flowchart LR
    A["rotas.txt"] --> B["capturar.py (Playwright)"]
    B --> C["Etapa 1: Login Manual no Chromium"]
    C -- "Sessão salva em perfil_sessao/" --> D["Etapa 2: Loop nas Rotas"]
    D --> E["capturas/001_rota/index.html"]
    D --> F["capturas/001_rota/preview.png"]
```

1. **Leitura das rotas:** o script lê `rotas.txt`, separa a primeira URL como página de autenticação e enfileira as demais.
2. **Contexto persistente:** o Chromium é iniciado com `launch_persistent_context` apontando para `perfil_sessao/`, reaproveitando a sessão entre execuções.
3. **Captura fiel ao que o usuário vê:** em cada rota, o script aguarda a rede estabilizar (`wait_until="networkidle"`) mais `1s` de margem para animações/renders de JS, gravando o HTML do DOM montado e a captura de tela inteira.

---

## 📁 Estrutura do Projeto

```text
.
├── capturar.py        # Script principal de login assistido e captura
├── requirements.txt   # Dependências Python (playwright)
├── rotas.example.txt  # Modelo de arquivo de rotas
├── README.md          # Documentação do projeto
├── .gitignore         # Ignora capturas/, perfil_sessao/ e rotas.txt
│
│   # Gerados/usados localmente (ignorados pelo Git):
├── rotas.txt          # Sua lista real de URLs
├── perfil_sessao/     # Cookies e sessão persistente do Chromium
└── capturas/          # Saída organizada por rota
    ├── 001_dashboard/
    │   ├── index.html
    │   └── preview.png
    └── 002_pedidos/
        ├── index.html
        └── preview.png
```

---

## 🔒 Privacidade e Segurança

- **Dados sensíveis protegidos no `.gitignore`:** as pastas `capturas/` (telas e HTMLs), `perfil_sessao/` (cookies e tokens de login) e o arquivo `rotas.txt` (URLs internas) já estão ignorados para evitar vazamento acidental ao subir o projeto.
- **Uso responsável:** utilize esta ferramenta apenas em sistemas próprios ou para os quais você tenha autorização explícita.
