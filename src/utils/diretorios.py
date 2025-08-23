import os
import requests
from .terminal import Cor


def eh_um_repositorio(caminho_diretorio: str) -> bool:
    """Verifica se o diretório especificado é um repositório Git."""
    try:
        return ".git" in os.listdir(caminho_diretorio)
    except PermissionError:
        return False


def pegar_repositorios_remotos(usuario: str) -> list[str]:
    """Pega a lista de repositórios de um usuário no GitHub."""
    url = f"https://api.github.com/users/{usuario}/repos"
    params = {"per_page": 100, "page": 1}
    repositorios = []

    while True:
        resposta = requests.get(url, params=params)
        if resposta.status_code != 200:
            raise Exception(f"Erro ao buscar repositórios: {resposta.status_code}")

        dados = resposta.json()
        if not dados:
            break

        repositorios.extend(repo["name"] for repo in dados)
        params["page"] += 1

    return repositorios


def pegar_lista_de_diretorios() -> list[str]:
    """Pega lista de diretorios do diretorio atual."""
    diretorio_atual = pegar_diretorio_atual()
    itens_no_diretorio = os.listdir(diretorio_atual)
    diretorios = []

    for item in itens_no_diretorio:
        caminho_item = os.path.join(diretorio_atual, item)

        if os.path.isdir(caminho_item) and item != ".git":
            eh_repo = eh_um_repositorio(caminho_item)
            if eh_repo:
                diretorios.insert(0, caminho_item)
            elif eh_repo is False:
                diretorios.append(caminho_item)

    diretorios.insert(0, "..")
    return diretorios


def imprimir_diretorios(diretorios: list[str], remote: bool = False) -> None:
    """Imprime a lista de diretorios passada como parâmetro.

    Caso o parâmetro remote seja True, não adiciona labels.
    """
    for idx, diretorio in enumerate(diretorios, 1):
        if not remote:
            print(f"{idx}. {diretorio_atual_formatado(diretorio)}")
        else:
            print(f"{idx}. {diretorio}")


def pegar_diretorio_atual() -> str:
    """Pega o caminho do diretório atual."""
    return os.getcwd()


def diretorio_atual_formatado(caminho_diretorio: str) -> str:
    """Retorna o nome do diretório atual formatado.

    O nome do diretório é formatado com cores para indicar se o diretório
    é um repositório Git ou não.
    """
    nome_diretorio = os.path.basename(caminho_diretorio)
    if nome_diretorio == "..":
        nome_diretorio += f" {Cor.BLUE}<voltar>{Cor.ENDC}"
    elif not eh_um_repositorio(caminho_diretorio):
        nome_diretorio += f" {Cor.FAIL}<not-repo>{Cor.ENDC}"
    else:
        nome_diretorio += f" {Cor.GREEN}<repo>{Cor.ENDC}"

    return nome_diretorio

def trocar_para_diretorio_especifico(caminho_completo: str) -> None:
    """Troca para o diretório especificado, caso ele exista.

    Se o diretório não existir, volta para o diretório pai.
    """
    try:
        os.chdir(caminho_completo)
    except (FileNotFoundError, PermissionError, TypeError):
        os.chdir("..")
        

def escolher_repositorio(repositorios: list[str]) -> int:
    """Pede ao usuário escolher um repositório dentre a lista fornecida."""
    while True:
        escolha = input("\nEscolha um número ou '.' para cancelar: ").strip()
        if escolha == ".":
            return -1
        if escolha.isdigit() and 1 <= int(escolha) <= len(repositorios):
            return int(escolha) - 1
        else:
            print(f"{Cor.FAIL}Opção inválida. Tente novamente.{Cor.ENDC}")