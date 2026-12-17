"""Fases do ciclo de digitação exibidas pela interface."""

from enum import Enum


class Phase(Enum):
    EDITING = "editing"      # editando o texto
    COUNTDOWN = "countdown"  # contagem antes de começar/continuar
    TYPING = "typing"        # digitando
    PAUSED = "paused"        # pausado (manual ou automático)
    DONE = "done"            # texto concluído
