import discord
import requests
from discord.ext import commands

TOKEN = 'MTQ3NjM0ODQyMjI1NTgwNDQ4Ng.GnIsq1.r2L8mpcCd-75EDIMrr0xx5YjXnSYFfmGkTxXD0'
API_KEY = '7f5cb2793d34e6772ee7b1cdaf28d0f6'

# This bot uses "all" to save credits
intents = discord.Intents.default()
intents.message_content = True
bot = commands.Bot(command_prefix='!', intents=intents)

@bot.event
async def on_ready():
    print(f'✅ Bot is online as {bot.user}')

@bot.command()
async def soccer(ctx):
    """Type !soccer to get the best picks from all major leagues at once"""
    await ctx.send("🔍 Scanning matches for today...")
    
    # Using 'soccer' as the sport key gets multiple leagues in one request (Saves credits!)
    url = f'https://api.the-odds-api.com/v4/sports/soccer/odds'
    params = {
        'api_key': API_KEY,
        'regions': 'eu', # European bookmakers usually have better soccer odds
        'markets': 'h2h',
        'oddsFormat': 'decimal'
    }
    
    try:
        response = requests.get(url, params=params)
        data = response.json()

        if not data:
            await ctx.send("No major soccer matches found for the next few hours.")
            return

        # We only want to show the TOP 5 most 'reliable' matches (lowest odds)
        predictions = []
        for game in data[:15]: # Look at the next 15 scheduled games
            home = game['home_team']
            away = game['away_team']
            league = game['sport_title']
            
            # Find the favorite from the first bookmaker
            bookmaker = game['bookmakers'][0]
            outcomes = bookmaker['markets'][0]['outcomes']
            favorite = min(outcomes, key=lambda x: x['price'])
            
            # Only suggest if odds are decent (e.g., favorite is likely to win)
            if favorite['price'] < 2.0:
                predictions.append(f"⚽ **{league}**: {home} vs {away}\n✨ **Pick:** {favorite['name']} @ {favorite['price']}\n")

        if predictions:
            full_message = "🏆 **TODAY'S TOP SOCCER PICKS** 🏆\n\n" + "\n".join(predictions[:5])
            await ctx.send(full_message)
        else:
            await ctx.send("No high-confidence picks found right now.")

    except Exception as e:
        await ctx.send(f"❌ Error: {e}")

bot.run(TOKEN)