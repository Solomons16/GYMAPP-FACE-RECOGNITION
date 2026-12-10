# -*- coding: utf-8 -*-
# membresia.py — vigencia de la membresía de un socio.
from datetime import date


def membresia_vigente(vence, activo):
    """True si la persona está activa y su membresía no ha vencido (fecha >= hoy)."""
    if not activo:
        return False
    try:
        return date.fromisoformat(vence) >= date.today()
    except (ValueError, TypeError):
        return False
