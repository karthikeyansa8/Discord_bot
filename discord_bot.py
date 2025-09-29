
import discord
from discord.ext import commands
from dotenv import load_dotenv
import asyncio
import logging
from image_comparison_bot import ImageComparison

import os

# https://guide.pycord.dev/interactions/ui-components/dropdowns

load_dotenv()

DISCORD_BOT_TOKEN = os.getenv('DISCORD_BOT_TOKEN')


intents = discord.Intents.default()

intents.message_content = True
intents.members = True          # Enable members intent if needed
intents.presences = False      # Enable presence intent only if required


bot = commands.Bot(command_prefix='/', intents=intents)

channel_id = os.getenv('channel_id')  # ---->  Replace with your channel id

@bot.event
async def on_ready():
    
    logging.info(f'{bot.user} has connected to Discord!')
    
    print(f'{bot.user} has connected to Discord!')
    
    # Sync the application commands (slash commands)
    await bot.tree.sync()
    logging.info("Slash commands synced.")

    channel = bot.get_channel(channel_id)
    
    if channel:
        await channel.send("Hey! I'm here to compare your images...")

# Register the slash command
@bot.tree.command(name="imagecompare", description="Compare uploaded images")
async def image_compare(interaction: discord.Interaction):
    
    await interaction.response.send_message("Please upload TWO or more images you want to compare.")
    logging.info("Waiting for user to upload images for comparison.")

    def check(message):
        return (
            message.author == interaction.user and
            message.channel == interaction.channel and
            len(message.attachments) > 0
        )

    try:
        while True:
            # Wait for message with image attachments
            message = await bot.wait_for("message", timeout=60.0, check=check)
            
            # Check if the user uploaded fewer than 2 images
            if len(message.attachments) < 2:
                await interaction.followup.send("Please upload two or more images to compare.")
                continue  # Repeat the loop until they upload at least 2 images

            # If two or more images are uploaded, proceed with processing
            comparison = ImageComparison()
            
            logging.info("Image comparison process started...")
            
            await comparison.fetch_images_from_discord(channel_id)
            
            logging.info("Image comparison completed and results sent to Discord.")
            await interaction.followup.send("Image comparison completed.")
            
            print("Image comparison completed.")
            break  # Exit the loop once processing is done

    except asyncio.TimeoutError:
        await interaction.followup.send("Image comparison request timed out. Please try again.")


print(DISCORD_BOT_TOKEN)
bot.run(DISCORD_BOT_TOKEN)

