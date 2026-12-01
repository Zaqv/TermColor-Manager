<div align="center">

<pre>
████████╗███████╗██████╗ ███╗   ███╗ ██████╗ ██████╗ ██╗      ██████╗ ██████╗
╚══██╔══╝██╔════╝██╔══██╗████╗  ████║██╔════╝██╔═══██╗██║     ██╔═══██╗██╔══██╗
   ██║   █████╗  ██████╔╝██╔████╔██║██║     ██║   ██║██║     ██║   ██║██████╔╝
   ██║   ██╔══╝  ██╔══██╗██║╚██╔╝██║██║     ██║   ██║██║     ██║   ██║██╔══██╗
   ██║   ███████╗██║  ██║██║ ╚═╝ ██║╚██████╗╚██████╔╝███████╗╚██████╔╝██║  ██║
   ╚═╝   ╚══════╝╚═╝  ╚═╝╚═╝     ╚═╝ ╚═════╝ ╚═════╝ ╚══════╝ ╚═════╝ ╚═╝  ╚═╝
                               ╲
                                ╲━━━━━━━ By Zaqv43
</pre>

### Personalize as cores das suas ferramentas de terminal

Escolha entre presets ou informe uma cor em HEX/RGB. O TermColor Manager encontra as ferramentas compatíveis, cria backups e aplica as alterações.

[![CI](https://img.shields.io/github/actions/workflow/status/Zaqv/TermColor-Manager/ci.yml?branch=main&style=for-the-badge&label=CI)](https://github.com/Zaqv/TermColor-Manager/actions)
[![Versão](https://img.shields.io/github/v/tag/Zaqv/TermColor-Manager?style=for-the-badge&label=vers%C3%A3o&color=5aaaff)](https://github.com/Zaqv/TermColor-Manager/releases)
[![Licença MIT](https://img.shields.io/badge/licen%C3%A7a-MIT-2ea44f?style=for-the-badge)](LICENSE)
[![Python 3.9+](https://img.shields.io/badge/python-3.9%2B-3776ab?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)

</div>

---

## Navegação

[Visão geral](#visao-geral) · [Sistemas](#sistemas-suportados) · [Instalação](#instalacao) · [Primeiros passos](#primeiros-passos) · [Ferramentas](#ferramentas-integradas) · [Perfis](#perfis-de-cor) · [Comandos](#comandos) · [Backup e restauração](#backup-e-restauracao) · [Desinstalação](#desinstalacao)

<a id="visao-geral"></a>

## 🎨 Visão geral

O **TermColor Manager** é uma ferramenta para Linux que personaliza as cores de aplicativos de terminal e ferramentas TUI em um só lugar. Funciona em distribuições como Ubuntu, KDE neon, Linux Mint, Arch e Fedora.

### ✨ O que ele oferece

| Recurso | Como funciona |
| --- | --- |
| **40 presets** | Escolha uma cor pronta ou digite HEX (`#ff0080`) ou RGB (`255, 0, 128`). |
| **Prévia de cor** | Confira a amostra, o valor HEX e os componentes RGB antes de aplicar. |
| **Detecção automática** | Localiza ferramentas instaladas e mostra opções compatíveis. |
| **Aplicação seletiva** | Aplique a cor em todas as ferramentas detectadas ou escolha manualmente. |
| **Backups e restauração** | Preserve as configurações anteriores e restaure-as pelo menu. |
| **Perfis e histórico** | Salve combinações de cores e consulte alterações anteriores. |
| **Atualização automática** | Verifica novas tags ao iniciar; se houver uma versão nova, atualiza e reinicia o aplicativo. |

O programa é escrito em Python e não exige dependências Python externas.
O banner do aplicativo usa um gradiente de quatro tons, do ciano ao azul-claro. Se você escolher o próprio TermColor Manager como ferramenta e definir uma cor, essa cor personalizada será usada no banner.

<a id="sistemas-suportados"></a>

## 🖥️ Sistemas suportados

O TermColor Manager foi desenvolvido para distribuições Linux. O instalador reconhece `apt`, `dnf`, `yum`, `pacman`, `zypper` e `apk` e instala os pré-requisitos quando possível. No Gentoo, instale Python 3 com suporte a `venv`/`pip` e Git via Portage antes de executar o instalador.

| Sistema | Situação / comando para instalar os pré-requisitos |
| --- | --- |
| **Debian / Ubuntu / Linux Mint** | `sudo apt update && sudo apt install -y python3 python3-venv git` |
| **Fedora** | `sudo dnf install -y python3 python3-pip git` |
| **RHEL / Rocky Linux / AlmaLinux** | `sudo dnf install -y python3 python3-pip git` (atuais) ou `sudo yum install -y python3 python3-pip git` (versões antigas) |
| **Arch Linux / Manjaro** | `sudo pacman -S --needed python python-pip git` |
| **Gentoo** | `sudo emerge --ask dev-lang/python dev-vcs/git` — confira se o Python tem suporte a `venv`. |
| **openSUSE** | `sudo zypper install python3 python3-pip git` |
| **Alpine Linux** | `doas apk add python3 py3-pip git` (ou execute `apk add python3 py3-pip git` como root) |

O instalador cria um ambiente Python isolado no diretório do usuário, evitando alterar o Python gerenciado pela distribuição. O suporte de cada integração é independente: aplicativos gráficos ou ausentes numa distribuição não serão configurados ali.

<a id="instalacao"></a>

## 📦 Instalação

### ⚡ Instalação rápida

```bash
curl -fsSL https://raw.githubusercontent.com/Zaqv/TermColor-Manager/main/install.sh | bash
```

O instalador verifica Python 3, Git e suporte a ambientes virtuais. Ele tenta instalar pré-requisitos ausentes automaticamente nas distribuições com `apt`, `dnf`, `yum`, `pacman`, `zypper` ou `apk`. Se preferir instalar os pré-requisitos manualmente, use o comando da sua distribuição na tabela acima e, em seguida, instale o TermColor Manager:

### 🛠️ Instalação manual

```bash
git clone https://github.com/Zaqv/TermColor-Manager.git
cd TermColor-Manager
./install.sh
```

Depois da instalação, abra um terminal novo e execute:

```bash
termcolor
```

Se quiser usar o comando na sessão de terminal que já estava aberta durante a instalação, carregue o arquivo do shell uma vez (`source ~/.bashrc` no Bash ou `source ~/.zshrc` no Zsh). Isso atualiza o PATH; não é necessário reiniciar o computador.

<a id="primeiros-passos"></a>

## 🚀 Primeiros passos

Execute:

```bash
termcolor
```

Use as setas e Enter para navegar. Você pode aplicar a cor a todas as ferramentas detectadas, selecionar ferramentas individualmente ou restaurar as configurações anteriores.

### 🎨 Formatos de cor

No campo **RGB/HEX**, informe qualquer um dos formatos abaixo:

```text
#RRGGBB       Exemplo: #ff0080
RRGGBB        Exemplo: ff0080
R, G, B       Exemplo: 255, 0, 128
rgb(R, G, B)  Exemplo: rgb(255, 0, 128)
```

Os valores RGB aceitam componentes entre 0 e 255. A prévia mostra a cor e pede confirmação antes da aplicação. Se a cor for digitada manualmente em HEX ou RGB, o programa também permite salvá-la como perfil.

<a id="perfis-de-cor"></a>

## 🎨 Perfis de cor: criar, usar, importar e exportar

Um perfil guarda **uma cor e a lista de ferramentas** onde ela será aplicada. É útil para alternar entre temas ou levar a mesma configuração para outro computador.

### Criar um perfil

1. No menu principal, escolha **Apply to all installed tools** ou **Choose manually**.
2. Digite uma cor em HEX/RGB e confirme a aplicação.
3. Quando o programa perguntar **Save this as a color profile?**, responda `y`/`s` e digite um nome, por exemplo `Ocean Blue`.

O perfil fica salvo localmente em `~/.config/termcolor-manager/profiles/`. Presets escolhidos pela lista não abrem automaticamente a pergunta de salvar; para criar um perfil, digite a cor no campo RGB/HEX.

### Gerenciar pelo menu principal

Abra `termcolor` e escolha **Manage color profiles**. Nesse menu você pode listar perfis, aplicar um perfil salvo, importar um arquivo JSON, exportar um perfil para JSON ou excluir um perfil. As opções **Import profile from share code** e **Export profile as share code** também ficam diretamente no menu principal.

Para compartilhar sem arquivo, escolha **Export profile as share code**, selecione um perfil e copie o código exibido. Ele inclui o nome, a cor (HEX e RGB) e as ferramentas do perfil. A outra pessoa escolhe **Import profile from share code**, cola o código e revisa os detalhes e a prévia; só será salvo depois de escolher **Import profile**. Há uma opção **Back** selecionável nas telas de revisão e seleção. Se o nome já existir, o programa pede confirmação antes de substituir.

O código é uma representação portátil codificada em Base64 com verificação contra erros de cópia; não é criptografia e não deve ser usado para esconder informações confidenciais.

### Importar e exportar pelo terminal

```bash
# Ver perfis salvos
termcolor profiles list

# Exportar "Ocean Blue" para um arquivo que pode ser copiado
termcolor profiles export "Ocean Blue" ~/Ocean-Blue.json

# Importar o JSON nesta instalação
termcolor profiles import ~/Ocean-Blue.json

# Aplicar ou excluir o perfil
termcolor profiles apply "Ocean Blue"
termcolor profiles delete "Ocean Blue"
```

Se já existir um perfil com o mesmo nome (ou o arquivo de exportação já existir), a operação não sobrescreve por padrão. Para confirmar a substituição explicitamente, acrescente `--overwrite` ao comando `import` ou `export`.

Um arquivo exportado é JSON simples, por exemplo:

```json
{
  "name": "Ocean Blue",
  "color": "00aaff",
  "apps": ["btop", "cava"]
}
```

Ao aplicar o perfil, ferramentas que não estão instaladas são ignoradas; as que estiverem disponíveis recebem a cor salva.

<a id="ferramentas-integradas"></a>

## 🧰 Ferramentas integradas

O TermColor Manager aplica configurações às ferramentas suportadas que estiverem instaladas:

| Categoria | Ferramentas |
| --- | --- |
| **Informações do sistema** | Fastfetch, Neofetch, cpufetch, Macchina |
| **Terminais** | Konsole, Kitty, Alacritty, Foot, WezTerm |
| **Shells e prompts** | Bash, Zsh, Fish, Starship, Powerlevel10k, Oh My Zsh, Oh My Bash |
| **TUI e utilitários** | Btop, Cava, tty-clock, Tmux, Bat, Lolcat, Figlet, Pipes.sh |
| **Próprio aplicativo** | Banner do TermColor Manager |

Os fetches suportados também recebem cor no logo ASCII quando a ferramenta permite. Pipes.sh usa a cor ANSI mais próxima disponível, não uma cor RGB exata.

> **🌈 Pipes.sh:** novas execuções usam a cor atualizada sem precisar recarregar o shell depois que a integração já foi carregada. Uma animação que já está rodando precisa ser reiniciada.

> **🐚 Shells e tty-clock:** depois que a integração for carregada uma vez, Bash/Zsh atualizam a cor do prompt no próximo prompt, e Bash/Zsh/Fish usam a cor atualizada nas próximas execuções do `tty-clock`. Não precisa executar `source` de novo nem reiniciar o shell. Ao ativar a integração pela primeira vez em uma sessão que já estava aberta, carregue a configuração uma vez (`source ~/.bashrc`, `source ~/.zshrc` ou `source ~/.config/fish/config.fish`); um programa externo não consegue alterar diretamente o shell que o iniciou.

<a id="comandos"></a>

## ⌨️ Comandos

| Comando | Ação |
| --- | --- |
| `termcolor` | Abre o menu interativo |
| `termcolor update` | Procura e instala a versão mais recente |
| `termcolor version` | Exibe a versão instalada |
| `termcolor history` | Lista alterações recentes |
| `termcolor profiles list` | Lista os perfis salvos |
| `termcolor profiles apply NOME` | Aplica um perfil |
| `termcolor profiles import ARQUIVO.json` | Importa um perfil exportado |
| `termcolor profiles export NOME ARQUIVO.json` | Exporta um perfil para compartilhar ou guardar |
| `termcolor profiles delete NOME` | Exclui um perfil |
| `termcolor reset` | Restaura as opções padrão do próprio aplicativo |
| `termcolor uninstall` | Inicia a desinstalação |
| `termcolor --no-banner` | Oculta o banner nesta execução |
| `termcolor --verbose` | Ativa logs detalhados |

<a id="backup-e-restauracao"></a>

## 💾 Backup e restauração

Antes de modificar arquivos, o programa salva cópias em:

```text
~/.config/termcolor-manager/backups/<ferramenta>/
```

**Restore default** restaura o estado anterior à primeira alteração do TermColor Manager. Se um arquivo não existia originalmente, ele é removido durante a restauração. No Konsole, o reset também tenta restaurar os perfis e o esquema de cores anteriores.

O menu permite restaurar todas as ferramentas detectadas ou selecionar quais ferramentas restaurar. Alguns aplicativos aceitam recarregamento imediato; outros só leem a configuração ao iniciar. O TermColor Manager não reinicia terminais ou shells em uso.

Configurações, backups, histórico e perfis ficam em `~/.config/termcolor-manager/`.

<a id="desinstalacao"></a>

## 🗑️ Desinstalação

```bash
termcolor uninstall
```

O desinstalador pode restaurar as configurações originais antes de remover o aplicativo. Opções:

| Opção | Ação |
| --- | --- |
| `-y`, `--yes` | Não pede confirmação |
| `--restore` | Restaura as configurações das ferramentas |
| `--keep-data` | Mantém backups, perfis e histórico |

Se o comando `termcolor` não estiver disponível:

```bash
curl -fsSL https://raw.githubusercontent.com/Zaqv/TermColor-Manager/main/uninstall.sh | bash
```

<a id="problemas-conhecidos"></a>

## ⚠️ Problemas conhecidos

- **Cava, Btop, Tmux e Kitty:** o aplicativo tenta recarregar a configuração quando há suporte disponível; o resultado depende da versão e da configuração local.
- **Primeira ativação de uma integração de shell:** se o shell já estava aberto quando você aplicou a integração pela primeira vez, carregue seu arquivo de configuração uma vez. Depois disso, novas cores são lidas sem recarregar o shell.
- **Processos já abertos:** uma animação do `tty-clock` ou Pipes.sh que já está rodando não troca os argumentos recebidos ao iniciar; encerre e inicie apenas esse processo de novo.
- **Zsh recém-instalado:** se `~/.zshrc` ainda não existir, execute `touch ~/.zshrc` ou conclua o assistente `zsh-newuser-install`, depois abra o Zsh novamente.

Encontrou um problema? [Abra uma issue](https://github.com/Zaqv/TermColor-Manager/issues).

<a id="licenca"></a>

## 📄 Licença

Distribuído sob a licença [MIT](LICENSE).

<div align="center">

Feito por **Zaqv43**

</div>
