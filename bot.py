import argparse
import json

import discord
from discord.ext import commands
from discord.ext import tasks


class Bot(commands.Bot):

    channel: discord.TextChannel

    def __init__(self):
        super().__init__(intents=discord.Intents.all(), command_prefix=[])

        with open("bot.json") as file:
            data = json.load(file)
        self._channel_id = int(data["channel"])
        self._token = data["token"]

    async def setup_hook(self):
        self.setup.start()

    @tasks.loop(count=1)
    async def setup(self):
        await self.wait_until_ready()

        # Sync command tree if -s or --sync provided
        parser = argparse.ArgumentParser()
        parser.add_argument("-s", "--sync", action="store_true")
        args = vars(parser.parse_args())
        if args["sync"]:
            await self.tree.sync()

        # Fetch main channel
        self.channel = await self.fetch_channel(self._channel_id)

    def run(self):
        super().run(self._token)


bot = Bot()


@bot.event
async def on_message(message: discord.Message):
    if message.author.bot:
        return
    if not isinstance(message.channel, discord.DMChannel):
        return
    if not message.content:
        return
    await bot.channel.send(message.content)


@bot.tree.command(name="quit", description="Stop running this bot.")
async def quit(interaction: discord.Interaction):
    await interaction.response.send_message(":koala:")
    await bot.close()


bot.run()
