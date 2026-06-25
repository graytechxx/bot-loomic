import discord
from discord import ui
from discord.ext import commands,tasks
import aiohttp
import asyncio
import re
import json
import os
import ssl
from datetime import datetime

TOKEN = "MTQ3MTc3MzYyMjEyNDE1MDgxNg.GuHMf3.BsHKfKKuzleSm3LZ6JS49H16TV0JNOhkMeNLYw"
OWNER_ID = 1244304123034075307
ID_CHANNEL_REPORT = 1428264099061563442

intents = discord.Intents.default()
intents.message_content = True
bot = commands.Bot(command_prefix="!", intents=intents)
bot.remove_command('help')

# =========================================================
# DATABASE SERVER
# =========================================================

LIST_KOTA = {
    "ime": "zrvmg4",  
    "satumimpi": "http://gate-smrp.cbtp.co.id:30120",
    "indopride": "237yxy",
    "abrp": "7y66bb",
    "origami": "plj9dy",
    "nusav": "ele3bm",
    "glorix": "bjyd8b",
    "executive": "roek67",
    "noctis": "8r5lp3",
    "mercy": "xj9l5r",
    "ckrp": "zxmea5",
    "kotabaru": "mez5p7",
    "lastparadise": "eql83a",
    "portbaek": "kblaja",
    "kampoeng": "55kd96",
    "nexora": "ok3937",
    "cakrawala": "85mo8v",
    "riceredm": "lvazkj",
    "jingarena": "98yrzem",
    "retorika": "6j4z5j",
    "semart": "7qrv5r",
    "knrp": "gad5d7z",
    "ceritarp": "kr7k7d",
    "projectzero": "jygd5m",
    "bedaalam": "amavek",
    "garudaprime": "vgaqm5",
    "rumahkita": "bdx4lql",
    "solaris": "da5dzj",
    "sundapride": "lerd4oo",
    "moxie": "qqa4y56",
    "indozone": "jadyla",
    "kotakita": "r35px8"
}

# ==========================================
# CLASS UNTUK MODAL (POP-UP)
# ==========================================
class ReportModal(ui.Modal, title='Formulir Keluhan & Saran'):
    subjek = ui.TextInput(label='Subjek / Judul', placeholder='Contoh: Fitur Baru / Bug Finder', min_length=5, max_length=50)
    keluhan = ui.TextInput(label='Isi Keluhan atau Saran', style=discord.TextStyle.paragraph, placeholder='Jelaskan secara detail di sini...', min_length=10, max_length=1000)

    async def on_submit(self, interaction: discord.Interaction):
        channel = interaction.client.get_channel(ID_CHANNEL_REPORT)
        
        if channel:
            embed = discord.Embed(title="📩 LAPORAN KELUHAN MASUK", color=0xffa500, timestamp=datetime.now())
            embed.add_field(name="👤 Pengirim", value=f"{interaction.user.name} ({interaction.user.id})", inline=True)
            embed.add_field(name="🏙️ Server Asal", value=f"{interaction.guild.name}", inline=True)
            embed.add_field(name="📌 Subjek", value=self.subjek.value, inline=False)
            embed.add_field(name="📝 Keluhan/Saran", value=self.keluhan.value, inline=False)
            embed.set_footer(text=f"Server ID: {interaction.guild.id}")
            
            await channel.send(embed=embed)
            await interaction.response.send_message("✅ Laporan kamu sudah terkirim ke Developer. Terima kasih!", ephemeral=True)
        else:
            await interaction.response.send_message("❌ Gagal mengirim laporan. Channel tujuan tidak ditemukan.", ephemeral=True)

# ==========================================
# COMMAND REPORT (UNTUK USER)
# ==========================================
@bot.command(name="report", aliases=["saran", "keluhan"])
async def report(ctx):
    """Membuka Pop-up untuk melaporkan keluhan"""
    class ReportView(ui.View):
        @ui.button(label="Klik Untuk Lapor", style=discord.ButtonStyle.danger, emoji="📩")
        async def lapor_button(self, interaction: discord.Interaction, button: ui.Button):
            await interaction.response.send_modal(ReportModal())

    embed = discord.Embed(
        title="📩 Pusat Keluhan & Saran",
        description="Punya masalah atau ide fitur baru? Klik tombol di bawah untuk lapor langsung ke Developer.",
        color=0x34495e
    )
    await ctx.send(embed=embed, view=ReportView())

# ==========================================
# FITUR BROADCAST (KHUSUS OWNER)
# ==========================================
@bot.command(name="broadcast", aliases=["bc", "announcement"])
async def broadcast(ctx, *, pesan: str = None):
    """Mengirim pengumuman ke semua server yang meng-invite bot"""
    if ctx.author.id != OWNER_ID:
        return await ctx.send("⛔ Lu nggak punya akses buat kirim pengumuman global!")

    if not pesan:
        return await ctx.send("❓ Isi pesannya apa, Bos? Contoh: !bc Bot akan maintenance selama 1 jam.")
    confirm_msg = await ctx.send(f"⏳ Sedang mengirim pengumuman ke seluruh server... Mohon tunggu.")
    
    embed_bc = discord.Embed(
        title="📢 PENGUMUMAN PUSAT (DEVELOPER)",
        description=pesan,
        color=0xf1c40f,
        timestamp=datetime.now()
    )
    embed_bc.set_author(name="Finder Pro Official Update", icon_url=bot.user.display_avatar.url)
    embed_bc.set_thumbnail(url="https://r2.fivemanage.com/k0KxYdkGunlRrwyvguOM1/Pngtreeringbellnotificationicon_8517517.png")
    embed_bc.set_footer(text="Pesan ini dikirim secara otomatis ke seluruh mitra server.")

    berhasil = 0
    gagal = 0

    for guild in bot.guilds:
        target_channel = None
        for channel in guild.text_channels:
            if "general" in channel.name.lower() or "chat" in channel.name.lower():
                if channel.permissions_for(guild.me).send_messages:
                    target_channel = channel
                    break
        
        if not target_channel:
            for channel in guild.text_channels:
                if channel.permissions_for(guild.me).send_messages:
                    target_channel = channel
                    break
        
        if target_channel:
            try:
                await target_channel.send(embed=embed_bc)
                berhasil += 1
            except:
                gagal += 1
        else:
            gagal += 1

    await confirm_msg.edit(content=f"✅ *Broadcast Selesai!\n🚀 Berhasil dikirim ke: *{berhasil} Server*\n❌ Gagal/Tidak ada channel: *{gagal} Server**")

# ==========================================
# FITUR CEK SERVER (OWNER ONLY)
# ==========================================
@bot.command(name="cekserver", aliases=["listserver", "guilds"])
async def cekserver(ctx):
    """Melihat daftar server dengan tampilan yang lebih lega dan bersih"""

    if ctx.author.id != OWNER_ID:
        return

    total_guilds = len(bot.guilds)
    total_users = sum(guild.member_count for guild in bot.guilds)
    
    PINK_TUA = 0x95fdd1

    embed = discord.Embed(
        title="✨ SYSTEM DISTRIBUTION STATUS",
        color=PINK_TUA,
        timestamp=datetime.now()
    )
    
    embed.add_field(
        name="📊 STATISTICS",
        value=f"```ansi\n\u001b[1;35m> Total Guilds:\u001b[0m {total_guilds}\n\u001b[1;35m> Total Users :\u001b[0m {total_users}\n```",
        inline=False
    )

    server_list = ""
    for i, guild in enumerate(bot.guilds, start=1):
        # Format baru: Nama Server di atas, Detail di bawahnya agar lebih lega
        line = f"{i}. **{guild.name}**\n└─ ` {guild.id} ` | `{guild.member_count} Mbr`\n\n"
        
        # Cek limit karakter field (1024)
        if len(server_list) + len(line) > 1000:
            embed.add_field(name="📍 REGISTERED SERVERS", value=server_list, inline=False)
            server_list = line
        else:
            server_list += line

    if server_list:
        embed.add_field(name="📍 REGISTERED SERVERS", value=server_list, inline=False)

    embed.set_footer(
        text=f"Admin: {ctx.author.name} | Monitoring System", 
        icon_url=ctx.author.display_avatar.url
    )
    
    await ctx.send(embed=embed)

# ==========================================
# STATUS ROLLING (TASKS LOOP)
# ==========================================

@tasks.loop(seconds=1)
async def status_rolling():
    try:
        # Watching Kota 
        jumlah_kota = len(LIST_KOTA) if 'LIST_KOTA' in globals() else 0
        await bot.change_presence(activity=discord.Activity(
            type=discord.ActivityType.watching, 
            name=f"{jumlah_kota} Kota Terdaftar"))
        await asyncio.sleep(10)
        
        # Listening Commands
        await bot.change_presence(activity=discord.Activity(
            type=discord.ActivityType.listening, 
            name="!bantuan, !find, !report"))
        await asyncio.sleep(15)
        
        # Listening Dev
        await bot.change_presence(activity=discord.Activity(
            type=discord.ActivityType.listening, 
            name="Dev:FryAja, Grrr"))
        await asyncio.sleep(10)
        
        # Listening Info
        await bot.change_presence(activity=discord.Activity(
            type=discord.ActivityType.listening, 
            name="Free To Use"))
        await asyncio.sleep(10)
        
    except Exception as e:
        print(f"⚠️ Ada glitch di status rolling: {e}")

# ==========================================
# ON READY
# ==========================================
@bot.event
async def on_ready():
    print("---")
    print(f"✅ Login sebagai: {bot.user.name}")
    print(f"🆔 ID Bot: {bot.user.id}")
    print("---")
    
    # Menjalankan loop status jika belum berjalan
    if not status_rolling.is_running():
        status_rolling.start()
        print("🔃 Status Rolling: AKTIF")

# ==========================================
# FITUR FINDER (ENHANCED VERSION)
# ==========================================

# --- Fetch data dari server FiveM via cfx.re ---
async def fetch_server_data(session, identifier):
    """
    identifier bisa berupa:
      - CFX ID pendek (mis: "zrvmg4") — resolve via cfx.re/join
      - URL langsung (mis: "http://gate-smrp.cbtp.co.id:30120") — pake langsung
    Returns (data_dict, error_type)
    """
    try:
        # Step 1: tentukan endpoint server
        if identifier.startswith("http://") or identifier.startswith("https://"):
            ep = identifier.rstrip('/')
        else:
            join_url = f"https://cfx.re/join/{identifier}"
            async with session.get(join_url, headers={'User-Agent': 'Mozilla/5.0'},
                                   allow_redirects=False, timeout=10) as r:
                ep = r.headers.get('x-citizenfx-url', '').strip().rstrip('/')
                if not ep:
                    return None, "unresolvable"

        ua_headers = {'User-Agent': 'Mozilla/5.0'}

        # Step 2: grab info.json, dynamic.json, players.json secara paralel
        # dengan retry SSL dan timeout lebih panjang
        async def _grab(path):
            # Coba dengan SSL verification dulu
            for attempt in range(2):
                try:
                    kwargs = {'timeout': 12, 'headers': ua_headers}
                    if attempt == 1:
                        kwargs['ssl'] = False  # bypass SSL kalau gagal
                    async with session.get(f"{ep}/{path}", **kwargs) as resp:
                        if resp.status == 200:
                            return await resp.json(content_type=None)
                        else:
                            # Non-200 — jangan retry, langsung return None
                            return None
                except (ssl.SSLError,
                        aiohttp.client_exceptions.ClientConnectorCertificateError,
                        aiohttp.client_exceptions.ClientConnectorError):
                    continue  # retry with ssl=False
                except asyncio.TimeoutError:
                    return None
                except Exception as e:
                    print(f"[fetch] {path}: {type(e).__name__}")
                    return None
            return None

        info_j, dyn_j, players_j = await asyncio.gather(
            _grab("info.json"), _grab("dynamic.json"), _grab("players.json")
        )

        # Kategorikan error
        if dyn_j is None and players_j is None:
            # Cek apakah server sama sekali unreachable atau cuma lambat
            if info_j is not None:
                # info.json dapet tapi dynamic & players enggak → timeout
                return None, "timeout"
            return None, "offline"

        info_vars = (info_j or {}).get('vars', {}) if isinstance(info_j, dict) else {}
        try:
            sv_max = int(dyn_j.get('sv_maxclients', 0)) if dyn_j else 0
        except (TypeError, ValueError):
            sv_max = 0

        hostname = ''
        clients = 0
        if dyn_j:
            hostname = dyn_j.get('hostname', '')
            clients = dyn_j.get('clients', 0)
        elif players_j:
            clients = len(players_j)

        data = {
            'hostname': hostname,
            'clients': clients,
            'sv_maxclients': sv_max,
            'players': players_j or [],
            'vars': info_vars,
        }
        return data, None
    except Exception as e:
        print(f"[fetch] chain error: {e}")
        return None, "offline"


class PlayerPagination(discord.ui.View):
    def __init__(self, embeds):
        super().__init__(timeout=120) 
        self.embeds = embeds
        self.current_page = 0

    async def update_view(self, interaction: discord.Interaction):
        await interaction.response.edit_message(embed=self.embeds[self.current_page], view=self)

    @discord.ui.button(label="PREVIOUS", style=discord.ButtonStyle.secondary, emoji="⬅️")
    async def prev_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        if self.current_page > 0:
            self.current_page -= 1
            await self.update_view(interaction)
        else:
            await interaction.response.send_message("Halaman awal tercapai.", ephemeral=True)

    @discord.ui.button(label="NEXT", style=discord.ButtonStyle.secondary, emoji="➡️")
    async def next_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        if self.current_page < len(self.embeds) - 1:
            self.current_page += 1
            await self.update_view(interaction)
        else:
            await interaction.response.send_message("Halaman terakhir tercapai.", ephemeral=True)

    @discord.ui.button(label="DISMISS", style=discord.ButtonStyle.danger, emoji="🗑️")
    async def close_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.message.delete()

@bot.command(name="find", aliases=["ck"])
async def find(ctx, kota: str = None, *, tag: str = None):
    if not kota or not tag:
        return await ctx.send("❌ **Format Salah!** Gunakan: `!find [kota] [tag]`")

    kota_input = kota.lower()
    LIST_KOTA_LOWER = {k.lower(): v for k, v in LIST_KOTA.items()}

    if kota_input not in LIST_KOTA_LOWER:
        return await ctx.send(f"❌ **Kota {kota.upper()}** tidak terdaftar dalam database.")

    cfx_id = LIST_KOTA_LOWER[kota_input]
    msg_wait = await ctx.send(f"🛰️ **|** Menghubungkan ke **{kota.upper()}**...")

    async with aiohttp.ClientSession() as session:
        try:
            data, error = await fetch_server_data(session, cfx_id)
            if data is not None:
                try: await msg_wait.delete()
                except: pass

                players = data.get('players', [])
                clean_hostname = re.sub(r'\^[0-9]', '', data.get('hostname', ''))[:40]
                tag_lower = tag.lower()

                if tag_lower == "all":
                    matches = [f"`ID {p['id']:<4}` | {p['name']}" for p in players]
                    txt_hasil = "SEMUA WARGA"
                elif tag.isdigit():
                    matches = [f"`ID {p['id']:<4}` | {p['name']}" for p in players if str(p['id']) == tag]
                    txt_hasil = f"ID: {tag}"
                else:
                    matches = [f"`ID {p['id']:<4}` | {p['name']}" for p in players if tag_lower in p['name'].lower()]
                    txt_hasil = tag.upper()

                if not matches:
                    return await ctx.send(f"⚠️ **Pencarian Gagal:** Tidak ditemukan warga dengan tag `{tag.upper()}`.")

                per_page = 30
                chunks = [matches[i:i + per_page] for i in range(0, len(matches), per_page)]
                all_embeds = []

                icon_url = f"https://servers-live.fivem.net/servers/icon/{cfx_id}.png" if not cfx_id.startswith("http") else None
                banner_url = data.get('vars', {}).get('banner_detail') or data.get('vars', {}).get('banner_connecting')
                online, maks = data.get('clients', 0), data.get('sv_maxclients', 0)

                for i, chunk in enumerate(chunks):
                    embed = discord.Embed(
                        title=f"📡 LOOMIC FINDER: {kota.upper()}",
                        description=(
                            f"```ansi\n\u001b[1;34m[ SERVER ]\u001b[0m {clean_hostname.upper()}\n"
                            f"\u001b[1;34m[ TARGET ]\u001b[0m {txt_hasil}\n"
                            f"\u001b[1;34m[ RESULT ]\u001b[0m Ditemukan {len(matches)} Warga Online\n```\n"
                            f"📋 **DAFTAR PEMAIN (Hal {i+1}/{len(chunks)}):**\n" + "\n".join(chunk)
                        ),
                        color=0xab0a40
                    )
                    embed.set_thumbnail(url=icon_url)
                    if banner_url:
                        embed.set_image(url=banner_url)

                    embed.set_footer(
                        text=f"Total: {online}/{maks} Online | Page {i+1} of {len(chunks)} | {datetime.now().strftime('%H:%M:%S')}",
                        icon_url=ctx.author.display_avatar.url
                    )
                    all_embeds.append(embed)

                if len(all_embeds) > 1:
                    await ctx.send(embed=all_embeds[0], view=PlayerPagination(all_embeds))
                else:
                    await ctx.send(embed=all_embeds[0])

            else:
                # Error handling yang lebih informatif
                if error == "unresolvable":
                    await msg_wait.edit(content=f"❌ **Kota {kota.upper()}** tidak bisa dihubungi — ID server tidak valid atau sudah kadaluarsa.")
                elif error == "timeout":
                    await msg_wait.edit(content=f"⚠️ **{kota.upper()}** lambat merespon — server kemungkinan sepi atau sedang ada masalah koneksi. Coba lagi nanti.")
                else:
                    await msg_wait.edit(content=f"❌ **{kota.upper()}** sedang offline atau tidak bisa dijangkau. Server mungkin mati atau maintenance.")
        except Exception as e:
            print(f"[!find] Error: {e}")
            try: await msg_wait.edit(content="⚠️ **Koneksi Terputus:** Gagal mengambil data server.")
            except: pass

# ==========================================
# LIST KOTA PRO
# ==========================================
@bot.command(name="listkota", aliases=["cities"])
async def listkota(ctx):
    sorted_kota = sorted(LIST_KOTA.keys())
    list_nama = "\n".join([f"🔹 *{k.upper()}*" for k in sorted_kota])
    embed = discord.Embed(
        description=(
            f"🏙️ *DATABASE KOTA TERSEDIA*\n"
            f"━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
            f"Berikut adalah daftar server yang sudah terintegrasi ke dalam sistem Loomic Finder:\n\n"
            f"{list_nama}\n\n"
            f"━━━━━━━━━━━━━━━━━━━━━━━━━━"
        ),
        color=0x3498db,
        timestamp=datetime.now()
    )
    embed.set_author(
        name="Loomic Finder Service", 
        icon_url=ctx.bot.user.display_avatar.url
    )
    embed.add_field(
        name="🔎 *CARA TRACKING:*", 
        value=f"!find [nama_kota] [tag]\nContoh: !find SATUMIMPI LSRC", 
        inline=False
    )
    embed.set_footer(
        text=f"Total: {len(LIST_KOTA)} Server Terintegrasi", 
        icon_url=ctx.author.display_avatar.url
    )

    await ctx.send(embed=embed)

# ==========================================
# MENU BANTUAN
# ==========================================
@bot.command(name="bantuan", aliases=["help"])
async def bantuan(ctx):
    
    embed = discord.Embed(
        title="SYSTEM INTERFACE — LOOMIC FINDER",
        description=(
            "Selamat datang di Pusat Bantuan. Saat ini sistem berjalan dalam mode "
            "*Public Access (Free To Use)*.\n\n"
            "━━━━━━━━━━━━━━━━━━━━━━━━━━"
        ),
        color=0x2f3136, 
        timestamp=datetime.now()
    )

    embed.add_field(
        name="📡 GLOBAL TRACKING",
        value=(
            "▸ !find [kota] [tag] — Melacak TAG warga di kota tujuan.\n"
            "▸ !find [kota] all — Melacak SEMUA warga di kota tujuan.\n"
            "▸ !find [kota] 6969 — Melacak ID warga di kota tujuan.\n"
            "▸ !listkota — Menampilkan database kota aktif."
        ),
        inline=False
    )

    embed.add_field(
        name="📩 CUSTOMER SUPPORT",
        value=(
            "▸ !report — Ajukan keluhan, bug, atau saran fitur.\n"
            "Laporan Anda akan terkirim langsung ke tim Developer."
        ),
        inline=False
    )

    embed.add_field(
        name="📊 INFO SISTEM",
        value=f"▸ *Kota Terintegrasi:* {len(LIST_KOTA)} Kota\n▸ *Status:* Online-Sync",
        inline=True
    )
    
    embed.add_field(
        name="👑 DEVELOPER",
        value="▸ *Status:* Active\n▸ *Version:* 1.2 Beta",
        inline=True
    )

    embed.set_author(name="LOOMIC FINDER | MULTI SYSTEM", icon_url=bot.user.display_avatar.url)
    embed.add_field(name="━━━━━━━━━━━━━━━━━━━━━━━━━━", value="Gunakan bot ini dengan bijak. Seluruh aktivitas terekam oleh sistem.", inline=False)
    embed.set_footer(text=f"Server ID: {ctx.guild.id} • Diminta oleh {ctx.author.name}")

    await ctx.send(embed=embed)

bot.run(TOKEN)