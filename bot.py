import discord
import requests
import asyncio

# ========= CẤU HÌNH =========
DISCORD_TOKEN = "MTQ1MzQ5NDkzOTQzMzMwODM1Mw.GRrvIZ.QikGUJcYN6RLU2Jji-yTzJCQEVWtkGP4TtKDes"
CHANNEL_ID = 1453498134024949885  # ID channel #price-alert
SYMBOL = "HYPEUSDT"
INTERVAL = "5m"
LIMIT = 100
CHECK_INTERVAL = 300  # giây (5 phút)

# ============================

intents = discord.Intents.default()
client = discord.Client(intents=intents)

prev_above = None


def get_price_and_ma():
    url = "https://api.binance.com/api/v3/klines"
    params = {
        "symbol": SYMBOL,
        "interval": INTERVAL,
        "limit": LIMIT
    }

    data = requests.get(url, params=params, timeout=10).json()

    closes = [float(k[4]) for k in data[-90:]]
    ma90 = sum(closes) / len(closes)
    price = closes[-1]

    return price, ma90


async def alert_loop():
    global prev_above
    await client.wait_until_ready()
    channel = client.get_channel(CHANNEL_ID)

    print("Bot đang chạy và theo dõi giá...")

    while not client.is_closed():
        try:
            price, ma90 = get_price_and_ma()
            is_above = price > ma90

            if prev_above is not None and prev_above != is_above:
                msg = (
                    f"🔔 **HYPEUSDT CẮT MA90 (5m)**\n"
                    f"💰 Giá: {price:.6f}\n"
                    f"📈 MA90: {ma90:.6f}"
                )
                await channel.send(msg)
                print("Đã gửi cảnh báo")

            prev_above = is_above

        except Exception as e:
            print("Lỗi:", e)

        await asyncio.sleep(CHECK_INTERVAL)


@client.event
async def on_ready():
    print(f"Bot đã đăng nhập: {client.user}")
    client.loop.create_task(alert_loop())


client.run(DISCORD_TOKEN)
