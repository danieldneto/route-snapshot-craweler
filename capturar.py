import os
import re
from pathlib import Path
from urllib.parse import urlparse
from playwright.sync_api import sync_playwright

ARQUIVO_ROTAS = "rotas.txt"
DIRETORIO_SAIDA = Path("capturas")
DIRETORIO_SESSAO = Path("perfil_sessao")  # Mantém cookies e sessão salvos


def sanitizar_nome_pasta(url: str) -> str:
    """Transforma a URL ou path em um nome válido para diretório/arquivo."""
    parsed = urlparse(url)
    caminho = parsed.path.strip("/").replace("/", "_")
    if parsed.query:
        caminho += f"__query_{parsed.query.replace('&', '_').replace('=', '-')}"
    if not caminho:
        caminho = "home"
    return re.sub(r'[\\/*?:"<>|]', "", caminho)


def main():
    if not os.path.exists(ARQUIVO_ROTAS):
        print(f"Erro: Crie o arquivo '{ARQUIVO_ROTAS}' com as URLs.")
        return

    # Lê todas as linhas válidas (ignora linhas vazias e comentários com #)
    with open(ARQUIVO_ROTAS, "r", encoding="utf-8") as f:
        linhas = [linha.strip() for linha in f if linha.strip() and not linha.startswith("#")]

    if not linhas:
        print("Erro: Nenhuma URL encontrada no arquivo de rotas.")
        return

    # Primeira linha = tela de login
    url_login = linhas[0]
    # Demais linhas = telas a serem capturadas
    urls_captura = linhas[1:]

    if not urls_captura:
        print("Aviso: Apenas a URL de login foi informada, sem rotas para captura.")
        return

    DIRETORIO_SAIDA.mkdir(exist_ok=True)
    DIRETORIO_SESSAO.mkdir(exist_ok=True)

    with sync_playwright() as p:
        # Abre o navegador visível reaproveitando a sessão
        context = p.chromium.launch_persistent_context(
            user_data_dir=str(DIRETORIO_SESSAO),
            headless=False,
            viewport={"width": 1440, "height": 900},
        )
        page = context.pages[0] if context.pages else context.new_page()

        # --- ETAPA 1: LOGIN MANUAL ---
        print("\n" + "=" * 60)
        print("ETAPA 1: LOGIN NO SISTEMA")
        print("=" * 60)
        print(f"Abrindo tela de login: {url_login}")
        
        try:
            page.goto(url_login, wait_until="domcontentloaded", timeout=30000)
        except Exception as e:
            print(f"Aviso ao carregar login: {e}")

        print("\n>> Faça o login manualmente na janela do navegador que se abriu.")
        print(">> Certifique-se de que entrou no sistema com sucesso.")
        input(">> Pressione [ENTER] AQUI NO TERMINAL para iniciar a captura das telas...")

        # --- ETAPA 2: CAPTURA DAS DEMAIS TELAS ---
        total_rotas = len(urls_captura)
        print("\n" + "=" * 60)
        print(f"ETAPA 2: CAPTURANDO {total_rotas} TELAS")
        print("=" * 60)

        for idx, url in enumerate(urls_captura, start=1):
            nome_base = sanitizar_nome_pasta(url)
            pasta_rota = DIRETORIO_SAIDA / f"{idx:03d}_{nome_base}"
            pasta_rota.mkdir(parents=True, exist_ok=True)

            print(f"\n[{idx}/{total_rotas}] Acessando: {url}")

            try:
                # networkidle aguarda o carregamento das requisições AJAX/APIs com os dados mocados
                page.goto(url, wait_until="networkidle", timeout=30000)
                page.wait_for_timeout(1000)  # Aguarda pequenos renders ou animações de JS

                # 1. Salva o HTML com o DOM totalmente montado
                conteudo_html = page.content()
                caminho_html = pasta_rota / "index.html"
                with open(caminho_html, "w", encoding="utf-8") as f_out:
                    f_out.write(conteudo_html)

                # 2. Salva screenshot de página inteira para referência visual no React
                caminho_print = pasta_rota / "preview.png"
                page.screenshot(path=str(caminho_print), full_page=True)

                print(f"  -> Sucesso! Salvo em: {pasta_rota}")

            except Exception as e:
                print(f"  -> Falha ao processar {url}: {e}")

        context.close()
        print("\n" + "=" * 60)
        print("Todas as telas foram capturadas e salvas na pasta 'capturas/'!")
        print("=" * 60)


if __name__ == "__main__":
    main()