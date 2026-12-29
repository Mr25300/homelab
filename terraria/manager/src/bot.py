import os
import discord
from discord import app_commands

from server_manager import Server, get_server_list, get_server_status, start_server, stop_server


GUILD_ID = os.environ.get("GUILD_ID") or ""
BOT_TOKEN = os.environ.get("BOT_TOKEN") or ""


def get_list_embed(servers: dict[str, Server] | None = None, error: str | None = None) -> discord.Embed:
    embed = discord.Embed(
        title="Servers",
        description="Available Terraria servers:" if error is None else f"Failed to get available Terraria servers: {error}",
        color=discord.Color.green() if error is None else discord.Color.red()
    )

    if servers is not None:
        for slug, server in servers.items():
            embed.add_field(
                name=server.name,
                value="\n".join([
                    f"**Slug:** {slug}",
                    f"**Port:** {server.port}",
                    f"**Status:** {'Active' if server.running else 'Inactive'}"
                ])
            )

    return embed


def get_status_embed(slug: str, status: bool = False, error: str | None = None) -> discord.Embed:
    return discord.Embed(
        title=f"Server: {slug}",
        description=("Active" if status else "Inactive") if error is None else f"Failed to get server status: {error}",
        color=discord.Color.green() if error is None else discord.Color.red()
    )


def get_start_embed(slug: str, error: str | None = None) -> discord.Embed:
    return discord.Embed(
        title=f"Server: {slug}",
        description="Successfully started server" if error is None else f"Failed to start server: {error}",
        color=discord.Color.green() if error is None else discord.Color.red()
    )


def get_stop_embed(slug: str, error: str | None = None) -> discord.Embed:
    return discord.Embed(
        title=f"Server: {slug}",
        description="Successfully stopped server" if error is None else f"Failed to stop server: {error}",
        color=discord.Color.green() if error is None else discord.Color.red()
    )


def run():
    intents = discord.Intents.default()
    client = discord.Client(intents=intents)
    tree = app_commands.CommandTree(client)
    guild = discord.Object(id=int(GUILD_ID))

    @client.event
    async def on_ready():
        synced = await tree.sync(guild=guild)
        cmds = ", ".join([f'"{cmd.name}"' for cmd in synced])
        print(f"{client.user} is ready and synced {cmds} to guild {GUILD_ID}", flush=True)

    @tree.command(
        name="list",
        description="List the available Terraria servers",
        guild=guild
    )
    # @app_commands.describe()
    async def list(interaction: discord.Interaction):
        await interaction.response.defer(thinking=True)

        try:
            embed = get_list_embed(servers=get_server_list())
        except Exception as e:
            embed = get_list_embed(error=str(e))

        await interaction.followup.send(embed=embed)

    @tree.command(
        name="status",
        description="Get the status of a Terraria server",
        guild=guild
    )
    @app_commands.describe(
        slug="Slug of the Terraria server to get the status of"
    )
    async def status(interaction: discord.Interaction, slug: str):
        await interaction.response.defer(thinking=True)

        try:
            status = get_server_status(slug)
            embed = get_status_embed(slug, status=status)
        except Exception as e:
            embed = get_status_embed(slug, error=str(e))

        await interaction.followup.send(embed=embed)

    @tree.command(
        name="start",
        description="Start a Terraria server",
        guild=guild
    )
    @app_commands.describe(
        slug="Slug of the Terraria server to start"
    )
    async def start(interaction: discord.Interaction, slug: str):
        await interaction.response.defer(thinking=True)

        try:
            start_server(slug)
            error = None
        except Exception as e:
            error = str(e)

        await interaction.followup.send(embed=get_start_embed(slug, error))

    @tree.command(
        name="stop",
        description="Stop a Terraria server",
        guild=guild
    )
    @app_commands.describe(
        slug="Slug of the Terraria server to stop"
    )
    async def stop(interaction: discord.Interaction, slug: str):
        await interaction.response.defer(thinking=True)

        try:
            stop_server(slug)
            error = None
        except Exception as e:
            error = str(e)

        await interaction.followup.send(embed=get_stop_embed(slug, error))

    client.run(BOT_TOKEN)


if __name__ == "__main__":
    run()
