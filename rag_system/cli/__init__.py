"""Modular CLI entrypoint for Saiborui v2."""

from rag_system.cli.core_cmds import cli
from rag_system.cli.v2_cmds import register_v2_commands
from rag_system.cli.v3_cmds import register_v3_commands

register_v2_commands(cli)
register_v3_commands(cli)

__all__ = ["cli"]
