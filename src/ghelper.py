from typing import Literal, Callable, Optional, Any
from git import Git
from utils.criptografia import *
from utils.diretorios import *
from utils.persistencia import *
from utils.terminal import *
from sys import exit

class GitHelper:
    def __init__(self):
        self.settings = pegar_settings_json(Git().settings)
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

        self.opcoes = {
            "0": ("Selecionar repositorio",  self.__keybind(self.__trocar_diretorio)),
            "1": ("Configurações",           self.__keybind(self.__settings)),
            "C": ("Clonar repositório",      self.__keybind(self.__clonar_repositorio)),
            "S": ("Status",                  self.__keybind(lambda: (self.git.status(), esperar_enter()))),
            "Q": ("Commit (+ 'add .')",      self.__keybind(self.__realizar_commit)),
            "D": ("Checkout",                self.__keybind(self.__realizar_checkout)),
            "B": ("Branches",                self.__keybind(self.__branches)),
            "W": ("Push",                    self.__keybind(self.__executar_comando_pedindo_branch, self.git.push)),
            "E": ("Pull",                    self.__keybind(self.__executar_comando_pedindo_branch, self.git.pull)),
            "V": ("Abrir vscode",            self.__keybind(open_vscode)),
            "F": ("Sair",                    self.__keybind(exit))
        }


    def __keybind(self, func: Callable, *args: Any, **kwargs: Any) -> Callable:
        """ Callback para executar funções com argumentos. """
        def wrapper():
            func(*args, **kwargs)
        return wrapper


    def start(self):
        self.git.set_safe_directory()
        trocar_para_diretorio_especifico(str(self.git.repositorio))
        while True:
            self.git.repositorio = pegar_diretorio_atual()
            self.__display_header()
            
            for opcao, (descricao, _) in self.opcoes.items():
                print(f"{opcao}. {descricao}")
            
            if self.git.repositorio != self.ultimo_diretorio:
                salvar_em_background(self.git.settings)
            self.ultimo_diretorio = self.git.repositorio
            
            opcao = input(f"{Cor.UNDER}Escolha uma opção:{Cor.ENDC} ").strip().upper()
            clear_terminal()

            if opcao in self.opcoes:
                self.opcoes[opcao][1]()


    def __settings(self) -> None:
        """ Configurações do usuário. """
        def set_name() -> None:
            name = input("Nome: ").strip()
            if name != ".":
                self.git.name = name

        def set_email() -> None:
            email = input("Email: ").strip()
            if email != ".":
                self.git.email = email

        def set_token() -> None:
            token = input("Token: ").strip()
            if token != ".":
                if not token:
                    self.git.token = None
                else:
                    fernet_key = decode_to_bytes(str(self.git.fernet_key))
                    token_bytes = criptografar(token, fernet_key)
                    self.git.token = encode_to_string(token_bytes)

        opcoes = {"1": set_name, "2": set_email, "3": set_token}

        while True:
            clear_terminal()
            self.__imprimir_opcoes_settings()
            print(f"{Cor.BLUE}4. Salvar e Sair{Cor.ENDC}")
            opcao = input(f"\n{Cor.UNDER}Escolha uma opção:{Cor.ENDC} ").strip()

            if opcao == "4":
                break

            if opcao in opcoes:
                print("Para cancelar digite '.'")
                opcoes[opcao]()
                salvar_em_background(self.git.settings)
                

    def __display_header(self) -> None:
        """Exibe o cabeçalho da interface."""
        clear_terminal()
        self.__imprimir_opcoes_settings()

        print(f"\nRepositorio: {diretorio_atual_formatado(str(self.git.repositorio))}")
        if eh_um_repositorio(str(self.git.repositorio)) and (
            branch_atual := self.git.get_current_branch()
        ):
            print(f"Branch: {Cor.GREEN}<{branch_atual}>{Cor.ENDC}")
        print()


    def __imprimir_opcoes_settings(self) -> None:
        """Imprime as opções de configurações do usuário."""
        def formatar_info_configurada(label: str, valor: Optional[str], display: Optional[str]) -> str:
            """Formata a informação se configurada para exibição com cores."""
            if valor:
                return f"{label} {Cor.GREEN}{display}{Cor.ENDC}"
            return f"{label} {Cor.WARNING}não configurado{Cor.ENDC}"

        print(formatar_info_configurada(label="1. Usuario:", valor=self.git.name, display=self.git.name))
        print(formatar_info_configurada(label="2. Email:", valor=self.git.email, display=self.git.email))
        print(formatar_info_configurada(label="3. Token:", valor=self.git.token, display="configurado"))


    def __trocar_diretorio(self) -> None:
        """Troca o diretório atual."""
        diretorios = pegar_lista_de_diretorios()
        imprimir_diretorios(diretorios)
        idx_diretorio = escolher_repositorio(diretorios)
        if idx_diretorio == -1:
            return
        trocar_para_diretorio_especifico(diretorios[idx_diretorio])
        self.git.repositorio = pegar_diretorio_atual()

    
    def __clonar_repositorio(self) -> None:
        """Clona um repositório Git do usuário especificado."""
        print("Deixe em branco para usar seu nome de usuário")
        user = input("Nome do usuário (ou '.' para cancelar): ").strip() or self.git.name
        if not user:
            print("Usuário não configurado...")
            esperar_enter()
            return

        if user == ".":
            return
    
        repositorios = pegar_repositorios_remotos(user)
        imprimir_diretorios(repositorios, remote=True)
        idx_repositorio = escolher_repositorio(repositorios)
        if idx_repositorio == -1:
            return
        confirmar = input(f"Clonar {repositorios[idx_repositorio]}? [S/n]: ").strip()
        if confirmar in "sS" or confirmar == "":
            clear_terminal()
            self.git.clone(user, repositorios[idx_repositorio])
            trocar_para_diretorio_especifico(repositorios[idx_repositorio])
            # self.git.repositorio = pegar_diretorio_atual()
            esperar_enter()
        
        
    def __realizar_commit(self) -> None:
        """Realiza um commit com a mensagem especificada pelo usuário."""
        if not self.git.name or not self.git.email:
            print(f"{Cor.FAIL}Usuário não configurado.{Cor.ENDC}")
            esperar_enter()
            return
        
        self.git.set_git_user_configs()
        print("Digite '.' para voltar")
        msg = input("Mensagem do commit: ").strip()
        if msg == ".":
            return
        self.git.add()
        self.git.commit(msg)
        esperar_enter()
        


    def __executar_comando_pedindo_branch(self, command: Callable[[str], None]) -> None:
        """Pede ao usuário digitar o nome de uma branch e, se válido,
        executa o comando Git passado como parâmetro com o nome da branch como argumento."""
        print("Deixe em branco para usar a branch atual")
        print("Digite '.' para voltar")
        branch = input("Nome da branch: ").strip() or self.git.get_current_branch()
        if branch == ".":
            return
        command(branch)
        esperar_enter()
        
        
        
    def __realizar_checkout(self):
        """Realiza o checkout de uma branch."""
        self.git.list_branches(remote=False)
        self.git.list_branches(remote=True)
        self.__executar_comando_pedindo_branch(self.git.checkout)


    def __branches(self) -> None:
        """Gerencia as branches do repositório."""
        opcoes = {
            "1": ("Listar branches locais",  self.__keybind(self.git.list_branches, remote=False)),
            "2": ("Listar branches remotas", self.__keybind(self.git.list_branches, remote=True)),
            "3": ("Criar branch",            self.__keybind(self.__manipular_branch, "criar", self.git.create_branch)),
            "4": ("Renomear branch atual",   self.__keybind(self.__manipular_branch, "renomear", self.git.rename_branch)),
            "5": ("Deletar branch",          self.__keybind(self.__manipular_branch, "deletar", self.git.delete_branch)),
            "6": ("Checkout",                self.__keybind(self.__realizar_checkout)),
            "7": ("Voltar",                  self.__keybind(lambda: None))
        }
        
        while True:
            clear_terminal()
            for opcao, (descricao, _) in opcoes.items():
                print(f"{opcao}. {descricao}")
            opcao = input(f"\n{Cor.UNDER}Escolha uma opção:{Cor.ENDC} ").strip()
            clear_terminal()
            if opcao in opcoes:
                opcoes[opcao][1]()
            if opcao == "7":
                return


    def __manipular_branch(self, label: Literal["renomear", "deletar", "criar"], branch_op: Callable[[str], None]) -> None:
        """Manipula uma branch com base na função fornecida."""
        self.git.list_branches(remote=False)
        print("Para cancelar digite '.'")
        branch = input(f"Nome da branch que quer {label}: ").strip()
        if branch == ".":
            return
        branch_op(branch)
        esperar_enter()


if __name__ == "__main__":
    git_helper = GitHelper()
    git_helper.start()
