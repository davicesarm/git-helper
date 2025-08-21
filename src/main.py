from git import Git
from menu import imprimir_menu_principal_completo, opcao_branches, opcao_settings, opcao_trocar_diretorio
from utils.criptografia import encode_to_string, generate_key
from utils.diretorios import pegar_diretorio_atual, trocar_para_diretorio_especifico
from utils.git_utils import clonar_repositorio, executar_comando_pedindo_branch, realizar_commit
from utils.persistencia import pegar_settings_json, salvar_em_background
from utils.terminal import Cor, clear_terminal, esperar_enter, open_vscode


class GitHelper:
    def __init__(self):
        self.settings = pegar_settings_json(Git().__dict__)
        self.git = Git(
            name=self.settings.get("name"),
            email=self.settings.get("email"),
            token=self.settings.get("token"),
            fernet_key=self.settings.get("fernet_key"),
            repositorio=self.settings.get("repositorio"),
        )

        if not self.settings.get("fernet_key"):
            self.settings["fernet_key"] = encode_to_string(generate_key())
            salvar_em_background(self.settings)

        self.ultimo_diretorio = self.git.repositorio

    def run(self):
        self.git.set_safe_directory()
        trocar_para_diretorio_especifico(str(self.git.repositorio))
        self.git.repositorio = pegar_diretorio_atual()
        # Inicio do programa
        while True:
            imprimir_menu_principal_completo(self.git)
            if self.git.repositorio != self.ultimo_diretorio:
                salvar_em_background(self.git.__dict__)
            self.ultimo_diretorio = self.git.repositorio
            opcao = input(f"{Cor.UNDER}Escolha uma opção:{Cor.ENDC} ").strip().lower()

            clear_terminal()
            if opcao == "0":  # Trocar diretorio
                opcao_trocar_diretorio(self.git)

            elif opcao == "1":  # Configuracoes
                opcao_settings(self.git)

            elif opcao == "c":  # Clonar
                clonar_repositorio(self.git)

            elif opcao == "s":  # Status
                self.git.status()
                esperar_enter()

            elif opcao == "q":  # Commit
                realizar_commit(self.git)

            elif opcao == "d":  # Checkout
                self.git.list_branches(remote=False)
                self.git.list_branches(remote=True)
                executar_comando_pedindo_branch(self.git.checkout)

            elif opcao == "b":  # Branches
                opcao_branches(self.git)

            elif opcao == "w":  # Push
                executar_comando_pedindo_branch(self.git.push)

            elif opcao == "e":  # Pull
                executar_comando_pedindo_branch(self.git.pull)

            elif opcao == "v":  # Abrir vscode
                open_vscode()

            elif opcao == "f":  # Sair
                break
            else:
                continue
            
        
if __name__ == "__main__":
    git_helper = GitHelper()
    git_helper.run()
