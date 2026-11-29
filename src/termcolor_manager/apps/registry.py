from .alacritty import AlacrittyHandler
from .bash_zsh import BashHandler, ZshHandler
from .bat import BatHandler
from .btop import BtopHandler
from .cava import CavaHandler
from .fastfetch import FastfetchHandler
from .fish import FishHandler
from .foot import FootHandler
from .ghostty import GhosttyHandler
from .glow import GlowHandler
from .hyfetch import HyfetchHandler
from .kitty import KittyHandler
from .konsole import KonsoleHandler
from .macchina import MacchinaHandler
from .neofetch import NeofetchHandler
from .shell_frameworks import OhMyBashHandler, OhMyZshHandler, Powerlevel10kHandler
from .starship import StarshipHandler
from .termcolor import TermColorHandler
from .tmux import TmuxHandler
from .tty_clock import TtyClockHandler
from .wezterm import WeztermHandler
from .wrappers import (
    CpufetchHandler,
    FigletHandler,
    LolcatHandler,
    OnefetchHandler,
    PipesHandler,
    PokegoHandler,
    PokemonColorscriptsHandler,
)
from .yazi import YaziHandler

BUILTIN_HANDLERS = [
    FastfetchHandler,
    NeofetchHandler,
    CavaHandler,
    TtyClockHandler,
    BtopHandler,
    StarshipHandler,
    KittyHandler,
    AlacrittyHandler,
    FootHandler,
    KonsoleHandler,
    WeztermHandler,
    GhosttyHandler,
    TmuxHandler,
    FishHandler,
    BashHandler,
    ZshHandler,
    LolcatHandler,
    BatHandler,
    YaziHandler,
    GlowHandler,
    CpufetchHandler,
    OnefetchHandler,
    MacchinaHandler,
    FigletHandler,
    Powerlevel10kHandler,
    TermColorHandler,
    OhMyZshHandler,
    OhMyBashHandler,
    HyfetchHandler,
    PipesHandler,
    PokemonColorscriptsHandler,
    PokegoHandler,
]

_plugin_handlers = []


def register_plugin_handler(handler_class):
    _plugin_handlers.append(handler_class)


def all_handler_classes():
    return BUILTIN_HANDLERS + _plugin_handlers


def instantiate_all():
    return [handler_class() for handler_class in all_handler_classes()]


def detect_installed():
    return [handler for handler in instantiate_all() if handler.is_installed()]


def get_by_name(name):
    for handler in instantiate_all():
        if handler.name == name:
            return handler
    return None
