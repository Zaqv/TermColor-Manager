<div align="center">

```
████████╗███████╗██████╗ ███╗   ███╗ ██████╗ ██████╗ ██╗      ██████╗ ██████╗
╚══██╔══╝██╔════╝██╔══██╗████╗ ████║██╔════╝██╔═══██╗██║     ██╔═══██╗██╔══██╗
   ██║   █████╗  ██████╔╝██╔████╔██║██║     ██║   ██║██║     ██║   ██║██████╔╝
   ██║   ██╔══╝  ██╔══██╗██║╚██╔╝██║██║     ██║   ██║██║     ██║   ██║██╔══██╗
   ██║   ███████╗██║  ██║██║ ╚═╝ ██║╚██████╗╚██████╔╝███████╗╚██████╔╝██║  ██║
   ╚═╝   ╚══════╝╚═╝  ╚═╝╚═╝     ╚═╝ ╚═════╝ ╚═════╝ ╚══════╝ ╚═════╝ ╚═╝  ╚═╝
                               ╲
                                ╲━━━━━━━ By Zaqv43
```

**Personalize as cores das suas ferramentas de terminal com presets, hex ou RGB.**

[![CI](https://img.shields.io/github/actions/workflow/status/Zaqv/TermColor-Manager/ci.yml?branch=main&style=for-the-badge&label=CI)](https://github.com/Zaqv/TermColor-Manager/actions)
[![Versão](https://img.shields.io/github/v/tag/Zaqv/TermColor-Manager?style=for-the-badge&label=vers%C3%A3o&color=5aaaff)](https://github.com/Zaqv/TermColor-Manager/tags)
[![Licença](https://img.shields.io/badge/licen%C3%A7a-MIT-2ea44f?style=for-the-badge)](LICENSE)
[![Plataforma](https://img.shields.io/badge/plataforma-Linux-black?style=for-the-badge&logo=linux&logoColor=white)](#-instalação)
[![KDE neon](https://img.shields.io/badge/KDE%20neon-suportado-1d99f3?style=for-the-badge&logo=kde&logoColor=white)](#-instalação)
[![Python](https://img.shields.io/badge/python-3.9%2B-3776ab?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)

[![Último commit](https://img.shields.io/github/last-commit/Zaqv/TermColor-Manager?style=flat-square&label=%C3%BAltimo%20commit)](https://github.com/Zaqv/TermColor-Manager/commits/main)
[![Stars](https://img.shields.io/github/stars/Zaqv/TermColor-Manager?style=flat-square&label=stars)](https://github.com/Zaqv/TermColor-Manager/stargazers)
[![Issues](https://img.shields.io/github/issues/Zaqv/TermColor-Manager?style=flat-square&label=issues)](https://github.com/Zaqv/TermColor-Manager/issues)
[![Tamanho do repo](https://img.shields.io/github/repo-size/Zaqv/TermColor-Manager?style=flat-square&label=tamanho)](https://github.com/Zaqv/TermColor-Manager)
![Sem dependências](https://img.shields.io/badge/depend%C3%AAncias-nenhuma-success?style=flat-square)

</div>

---

## Sumário

- [O que é](#-o-que-é)
- [Recursos](#-recursos)
- [Instalação](#-instalação)
- [Como usar](#-como-usar)
- [Comandos](#-comandos)
- [Ferramentas suportadas](#-ferramentas-suportadas)
- [Resultados de testes](#-resultados-de-testes-kde-neon)
- [Backup e restauração](#-backup-e-restauração)
- [Desinstalar](#-desinstalar)
- [Plugins e novas ferramentas](#-plugins-e-novas-ferramentas)
- [Problemas conhecidos](#-problemas-conhecidos)
- [Licença](#-licença)

## 🎨 O que é

O **TermColor Manager** é uma ferramenta de terminal para Linux que altera, de uma vez só, a cor de várias ferramentas estéticas de CLI/TUI (Fastfetch, Cava, Btop, Starship, Kitty, Konsole e muitas outras).

Escolha entre 40 cores predefinidas, informe um código hexadecimal ou RGB e selecione onde aplicar. O programa edita os arquivos de configuração das ferramentas compatíveis.

Ele é escrito em Python puro, **sem nenhuma dependência externa**, e foca em Linux desktop moderno: Ubuntu, Kubuntu, **KDE neon**, Linux Mint, Arch, CachyOS, Fedora e derivadas.

## ✨ Recursos

| | Recurso | Descrição |
| :-: | --- | --- |
| 🖌️ | **40 cores predefinidas** | Escolha uma cor por nome ou informe hex (`#ff0000`) ou RGB (`255, 0, 128`) em um único campo |
| 🔍 | **Detecção automática** | Encontra sozinho as ferramentas instaladas e a distribuição Linux |
| 💾 | **Backup automático** | Copia cada arquivo antes de alterar |
| ♻️ | **Restaurar padrão** | Volta tudo ao que era antes, direto pelo menu |
| 🕘 | **Histórico** | Registra cada alteração feita |
| 📁 | **Perfis de cores** | Salve combinações e reaplique depois com um comando |
| 🔌 | **Plugins** | Adicione suporte a novas ferramentas soltando um arquivo `.py` |
| 🔄 | **Atualização fácil** | `termcolor update` e pronto |
| 🔄 | **Atualização automática** | Verifica tags novas ao iniciar e reinicia o processo para abrir a versão atualizada |
| 👁️ | **Prévia de cor** | Veja a amostra da cor ao lado dos presets e confirme hex e RGB antes de aplicar |
| 🧼 | **Interface limpa** | Navegue pelos menus com as setas; a tela e a prévia são atualizadas a cada escolha |
| 🎨 | **Banner dinâmico** | O banner muda para a cor que você escolheu |

## 📦 Instalação

### Em uma linha (recomendado)

```bash
curl -fsSL https://raw.githubusercontent.com/Zaqv/TermColor-Manager/main/install.sh | bash
```

### Manualmente

```bash
sudo apt update
sudo apt install -y python3 python3-pip git
git clone https://github.com/Zaqv/TermColor-Manager.git
cd TermColor-Manager
chmod +x install.sh
./install.sh
```

Depois, recarregue o terminal e abra a ferramenta:

```bash
source ~/.bashrc
termcolor
```

> **Dica:** o instalador instala `python3`, `pip` e `git` sozinho no Ubuntu/KDE neon (via `apt`) e contorna o erro `externally-managed-environment` do pip.

### Atualizar

```bash
termcolor update
```

## 🚀 Como usar

Ao rodar `termcolor`, o programa verifica atualizações, mostra o banner, a animação de inicialização e o menu:

```
████████╗███████╗██████╗ ███╗   ███╗ ██████╗ ██████╗ ██╗      ██████╗ ██████╗
╚══██╔══╝██╔════╝██╔══██╗████╗  ████║██╔════╝██╔═══██╗██║     ██╔═══██╗██╔══██╗
   ██║   █████╗  ██████╔╝██╔████╔██║██║     ██║   ██║██║     ██║   ██║██████╔╝
   ██║   ██╔══╝  ██╔══██╗██║╚██╔╝██║██║     ██║   ██║██║     ██║   ██║██╔══██╗
   ██║   ███████╗██║  ██║██║ ╚═╝ ██║╚██████╗╚██████╔╝███████╗╚██████╔╝██║  ██║
   ╚═╝   ╚══════╝╚═╝  ╚═╝╚═╝     ╚═╝ ╚═════╝ ╚═════╝ ╚══════╝ ╚═════╝ ╚═╝  ╚═╝
                               ╲
                                ╲━━━━━━━ By Zaqv43

> [1] Apply to all installed tools
  [2] Choose manually
  [3] Restore default
  [0] Exit

Use ↑/↓ to move through options and Enter to select. In the preset list, the color preview updates next to the selection.
```

| Opção | O que faz |
| :-: | --- |
| `1` | Permite navegar pelos presets com ↑/↓ e ver a prévia ao lado, ou informar um código RGB/HEX |
| `2` | Mostra a lista de ferramentas detectadas para você escolher quais alterar |
| `3` | Restaura as configurações originais a partir dos backups |
| `0` | Sai |

Hex aceita `#RRGGBB` ou `RRGGBB`. RGB aceita `R, G, B` ou `rgb(R, G, B)`, com cada componente entre 0 e 255. O campo RGB/HEX identifica o formato automaticamente. Uma entrada inválida não altera as configurações.

Após escolher uma cor, o programa exibe um cubo colorido compacto com os valores hex e RGB e pergunta se a cor está correta. Se responder não à confirmação de aplicação, volta à escolha de cores. A opção de salvar perfil aparece apenas para cores digitadas manualmente em RGB ou HEX, nunca para presets. Escolha **TermColor Manager (banner)** na seleção manual para alterar a cor do banner do próprio aplicativo.

## 💻 Comandos

| Comando | Descrição |
| --- | --- |
| `termcolor` | Abre o menu interativo |
| `termcolor history` | Mostra as alterações recentes |
| `termcolor profiles list` | Lista os perfis salvos |
| `termcolor profiles apply NOME` | Aplica um perfil salvo |
| `termcolor profiles delete NOME` | Apaga um perfil |
| `termcolor reset` | Reseta as configurações do próprio TermColor Manager |
| `termcolor update` | Atualiza para a tag de versão mais recente |
| `termcolor version` | Mostra a versão instalada |
| `termcolor uninstall` | Desinstala o TermColor Manager |
| `termcolor --verbose` | Ativa logs de debug |
| `termcolor --no-banner` | Esconde o banner nesta execução |

## 🧰 Ferramentas suportadas

<details open>
<summary><b>Informações do sistema</b></summary>

Fastfetch · Neofetch · Hyfetch · cpufetch · onefetch · macchina

</details>

<details open>
<summary><b>Terminais</b></summary>

Konsole · Kitty · Alacritty · Foot · WezTerm · Ghostty

</details>

<details open>
<summary><b>Shells e prompts</b></summary>

Bash · Zsh · Fish · Starship · Powerlevel10k · Oh My Zsh · Oh My Bash

</details>

<details open>
<summary><b>Ferramentas TUI e utilitários</b></summary>

Btop · Cava · tty-clock · Tmux · Yazi · Bat · Glow · Lolcat · Figlet · Pipes.sh · Pokemon Colorscripts · Pokego

TermColor Manager (banner) — altera a cor do banner do próprio aplicativo

</details>

## 🧪 Resultados de testes (KDE neon)

Resultados relatados pelo usuário. "Parcial" e "não funcionou" indicam que ainda falta diagnosticar/retestar; não são garantia de compatibilidade geral. Repositórios oficiais estão ligados quando disponíveis.

| Ferramenta | Resultado relatado |
| --- | --- |
| [Btop](https://github.com/aristocratos/btop) | Funcionou |
| [Konsole](https://invent.kde.org/utilities/konsole) | Funcionou bem |
| [Tmux](https://github.com/tmux/tmux) | Funcionou |
| [Bash](https://www.gnu.org/software/bash/) | Funcionou perfeitamente |
| [TermColor Manager](https://github.com/Zaqv/TermColor-Manager) | Banner funcionou |
| [Cava](https://github.com/karlstav/cava) | Foi relatado vermelho fixo; correção implementada, aguardando reteste |
| [Kitty](https://github.com/kovidgoyal/kitty) | Parcial: a cor mudou, mas não como esperado |
| [Foot](https://codeberg.org/dnkl/foot) | Parcial: comportamento relatado parecido com Kitty |
| [Neofetch](https://github.com/dylanaraps/neofetch) | Testado; não funcionou. Falta o erro/resultado detalhado para reproduzir |
| [tty-clock](https://github.com/xorg62/tty-clock) | Testado; não funcionou. Falta o erro/resultado detalhado para reproduzir |
| [Zsh](https://www.zsh.org/) | Inconclusivo: o assistente de primeira execução foi abortado |
| [Lolcat](https://github.com/busyloop/lolcat) | Inconclusivo: confirmar se o gradiente foi aplicado como esperado |
| [Bat](https://github.com/sharkdp/bat) | O comando `bat` encontrado era o BAT do Bacula, não o utilitário sharkdp/bat; a detecção foi corrigida |
| [cpufetch](https://github.com/Dr-Noob/cpufetch) | Falhou com 12 valores de cor em vez dos 15 esperados; correção feita, aguardando reteste |
| [macchina](https://github.com/Macchina-CLI/macchina) | Testado; não funcionou. Falta o erro/resultado detalhado para reproduzir |
| [FIGlet](https://github.com/cmatsuoka/figlet) | Testado; não funcionou. Falta o erro/resultado detalhado para reproduzir |
| [Powerlevel10k](https://github.com/romkatv/powerlevel10k) | Testado; não funcionou. Falta o erro/resultado detalhado para reproduzir |
| [Hyfetch](https://github.com/hykilpikonna/hyfetch) | Hyfetch 1.4.11 não aceita presets personalizados. A configuração anterior foi restaurada; a correção evita gravar configuração incompatível. Retestar após atualizar o Hyfetch |

Não testados porque a instalação não foi concluída: Fastfetch, Starship, Alacritty, WezTerm, Ghostty, Fish, Yazi, Glow, Onefetch, Oh My Zsh, Oh My Bash, Pipes.sh, Pokemon Colorscripts e Pokego.

## 💾 Backup e restauração

Antes de alterar qualquer arquivo, uma cópia é salva em:

```
~/.config/termcolor-manager/backups/<ferramenta>/
```

A opção **Restore default** do menu usa o backup mais recente de cada ferramenta.

No menu, escolha se quer restaurar **todas as ferramentas detectadas** ou **selecionar manualmente** quais restaurar.

Os dados do programa ficam em `~/.config/termcolor-manager/` (configuração, histórico, perfis e plugins).

## 🗑️ Desinstalar

```bash
termcolor uninstall
```

Ele pergunta se você quer restaurar as configurações originais das ferramentas antes de remover, limpa os blocos que o TermColor Manager adicionou em `~/.bashrc`, `~/.zshrc`, `config.fish` e `~/.p10k.zsh`, apaga os temas gerados, a pasta `~/.config/termcolor-manager` e o pacote.

Opções:

| Opção | Descrição |
| --- | --- |
| `-y`, `--yes` | Não pergunta nada |
| `--restore` | Restaura as configurações originais das ferramentas antes de remover |
| `--keep-data` | Mantém backups, perfis e histórico |

Se o comando `termcolor` não funcionar mais, use o script:

```bash
curl -fsSL https://raw.githubusercontent.com/Zaqv/TermColor-Manager/main/uninstall.sh | bash
```

## 🔌 Plugins e novas ferramentas

Para adicionar uma ferramenta, crie uma classe que herda de `AppHandler`:

```python
import os

from termcolor_manager import banner
from termcolor_manager.apps.base import AppHandler


class MinhaFerramentaHandler(AppHandler):
    name = "minha-ferramenta"
    display_name = "Minha Ferramenta"
    binary_names = ["minha-ferramenta"]
    config_paths = ["~/.config/minha-ferramenta/config"]

    def apply_color(self, hex_color):
        path = os.path.expanduser(self.config_paths[0])
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as handle:
            handle.write(f"accent_color=#{banner.normalize_hex(hex_color)}\n")
        return True
```

- **Como plugin:** salve o arquivo em `~/.config/termcolor-manager/plugins/`. Ele é carregado sozinho na próxima execução. Há um exemplo em [`plugins_example/`](plugins_example/).
- **Como parte do projeto:** adicione a classe em `src/termcolor_manager/apps/registry.py`, na lista `BUILTIN_HANDLERS`.

## ⚠️ Problemas conhecidos

- **Cava:** salva a cor e pede ao processo aberto para recarregar. A correção de cor está aguardando reteste no KDE neon.
- **Reload ao vivo:** Cava, Btop, Tmux e Kitty têm tentativas de reload específicas; WezTerm observa alterações no arquivo e recarrega automaticamente. Outros programas leem a configuração ao iniciar ou executar; não é seguro reiniciar automaticamente terminais e shells em uso. Bash/Zsh/Fish não podem recarregar o shell pai a partir de um processo filho.
- **Hyfetch antigo:** versões anteriores a 2.0.0 não suportam presets de cor personalizados; o TermColor deixa de sobrescrever a configuração nessas versões.
- **Zsh:** na primeira execução, responda `0` no assistente `zsh-newuser-install` para criar `~/.zshrc`, ou execute `touch ~/.zshrc`, depois abra o Zsh novamente.

Achou um problema? [Abra uma issue](https://github.com/Zaqv/TermColor-Manager/issues).

## 📄 Licença

Distribuído sob a licença **MIT**. Veja o arquivo [LICENSE](LICENSE).

<div align="center">

Feito por **Zaqv43**

</div>
