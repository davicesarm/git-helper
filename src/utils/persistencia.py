import os
import json
from multiprocessing import Process
from typing import Optional

_DIRETORIO_ARQUIVO = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
_CAMINHO_SETTINGS = os.path.join(_DIRETORIO_ARQUIVO, "settings", "settings.json")

def pegar_settings_json(default: dict[str, Optional[str]]) -> dict[str, Optional[str]]:
    """Lê e retorna as configurações do arquivo settings.json como um dicionário."""
    os.makedirs(os.path.dirname(_CAMINHO_SETTINGS), exist_ok=True)
    settings = default
    try:
        with open(_CAMINHO_SETTINGS, "r") as file:
            settings = _garantir_chaves(json.load(file), default)
    except (json.JSONDecodeError, FileNotFoundError):
        pass
    
    with open(_CAMINHO_SETTINGS, "w") as file:
        json.dump(settings, file, indent=4)
    
    return settings

def salvar_em_background(settings: dict) -> None:
    """Salva as configurações em um arquivo settings.json em segundo plano."""
    process = Process(target=_salvar_settings_json, args=(settings,))
    process.start()

def _garantir_chaves(settings: dict[str, Optional[str]], chaves_padrao: dict[str, Optional[str]]) -> dict[str, Optional[str]]:
    """Garante que todas as chaves do dicionário tenham um valor padrão."""
    for chave, valor_padrao in chaves_padrao.items():
        settings.setdefault(chave, valor_padrao)
    return settings

def _salvar_settings_json(settings: dict[str, Optional[str]]) -> None:
    """Salva as configurações em um arquivo settings.json no diretório do projeto."""
    os.makedirs(os.path.dirname(_CAMINHO_SETTINGS), exist_ok=True)
    with open(_CAMINHO_SETTINGS, "w") as file:
        json.dump(settings, file, indent=4)

