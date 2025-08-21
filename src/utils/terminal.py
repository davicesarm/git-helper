import os
import platform
import subprocess

class Cor:
    BLUE = "\033[94m"
    GREEN = "\033[92m"
    WARNING = "\033[93m"
    FAIL = "\033[91m"
    ENDC = "\033[0m"
    BOLD = "\033[1m"
    UNDER = "\033[4m"


def clear_terminal() -> None:
    """Limpa a tela do terminal."""
    if platform.system() == "Windows" and os.getenv("TERM") != "xterm":
        subprocess.run("cls", shell=True)
    else:
        subprocess.run("clear", shell=True)


def esperar_enter() -> None:
    """Espera o usuário pressionar enter para continuar."""
    input(f"{Cor.BOLD}\nAperte enter para continuar...{Cor.ENDC}")


def open_vscode() -> None:
    """Abre o Visual Studio Code no diretório atual."""
    os.system("code .")