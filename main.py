import os, io, zipfile
import discord
from discord import app_commands
from discord.ext import commands

TOKEN = os.getenv("DISCORD_TOKEN")
MAX_BYTES = 2 * 1024 * 1024
INTRO = """repeat task.wait() until game:IsLoaded()

-- ===================== VALTRIX ON TOP · DUELS =====================
do
    local Players = game:GetService("Players")
    local TweenService = game:GetService("TweenService")
    local player = Players.LocalPlayer
    local gui = Instance.new("ScreenGui")
    gui.Name = "VALTRIX_ON_TOP"
    gui.ResetOnSpawn = false
    gui.Parent = player:WaitForChild("PlayerGui")

    local panel = Instance.new("Frame")
    panel.AnchorPoint = Vector2.new(0.5, 0.5)
    panel.Position = UDim2.fromScale(0.5, 0.5)
    panel.Size = UDim2.fromOffset(330, 140)
    panel.BackgroundColor3 = Color3.fromRGB(12, 12, 15)
    panel.Parent = gui
    Instance.new("UICorner", panel).CornerRadius = UDim.new(0, 14)

    local border = Instance.new("UIStroke")
    border.Color = Color3.fromRGB(210, 35, 48)
    border.Thickness = 2
    border.Parent = panel

    local title = Instance.new("TextLabel")
    title.BackgroundTransparency = 1
    title.Size = UDim2.new(1, -20, 0, 58)
    title.Position = UDim2.fromOffset(10, 25)
    title.Font = Enum.Font.GothamBlack
    title.Text = "VALTRIX ON TOP 🔥"
    title.TextColor3 = Color3.new(1, 1, 1)
    title.TextScaled = true
    title.Parent = panel

    local sub = Instance.new("TextLabel")
    sub.BackgroundTransparency = 1
    sub.Size = UDim2.new(1, -20, 0, 24)
    sub.Position = UDim2.fromOffset(10, 90)
    sub.Font = Enum.Font.Gotham
    sub.Text = "DUELS • INICIALIZANDO"
    sub.TextColor3 = Color3.fromRGB(230, 65, 75)
    sub.TextSize = 14
    sub.Parent = panel

    panel.Size = UDim2.fromOffset(280, 120)
    TweenService:Create(panel, TweenInfo.new(0.45, Enum.EasingStyle.Back), {
        Size = UDim2.fromOffset(330, 140)
    }):Play()
    task.wait(2)
    TweenService:Create(panel, TweenInfo.new(0.35), {
        BackgroundTransparency = 1
    }):Play()
    task.wait(0.4)
    gui:Destroy()
end
"""

SAFE = "Solo para experiencias propias o pruebas autorizadas. No genera trampas para juegos ajenos, robo, bypasses ni abuso de RemoteEvents."

def build_luau(game, goal, features, style, notes):
    return INTRO + f'''
-- VΛLTRIX • SCRIPT BASE PARA EXPERIENCIA PROPIA
-- Experiencia: {game[:80]}
-- Objetivo: {goal[:400]}
-- Funciones solicitadas: {features[:400]}
-- Estilo: {style[:100]}
-- Notas: {notes[:400]}

local Players = game:GetService("Players")
local player = Players.LocalPlayer
local gui = Instance.new("ScreenGui")
gui.Name = "VALTRIX_Panel"
gui.ResetOnSpawn = false
gui.Parent = player:WaitForChild("PlayerGui")

local frame = Instance.new("Frame")
frame.Size = UDim2.fromOffset(300, 160)
frame.Position = UDim2.new(0.5, -150, 0.5, -80)
frame.BackgroundColor3 = Color3.fromRGB(15, 15, 18)
frame.Parent = gui
Instance.new("UICorner", frame).CornerRadius = UDim.new(0, 12)

local title = Instance.new("TextLabel")
title.BackgroundTransparency = 1
title.Size = UDim2.new(1, -20, 0, 55)
title.Position = UDim2.fromOffset(10, 15)
title.Text = "VΛLTRIX • {goal[:45]}"
title.TextColor3 = Color3.new(1, 1, 1)
title.Font = Enum.Font.GothamBold
title.TextScaled = true
title.Parent = frame

local close = Instance.new("TextButton")
close.Size = UDim2.new(1, -24, 0, 36)
close.Position = UDim2.fromOffset(12, 105)
close.Text = "CERRAR"
close.BackgroundColor3 = Color3.fromRGB(190, 30, 45)
close.TextColor3 = Color3.new(1, 1, 1)
close.Font = Enum.Font.GothamBold
close.Parent = frame
Instance.new("UICorner", close).CornerRadius = UDim.new(0, 8)
close.MouseButton1Click:Connect(function() gui:Destroy() end)
'''

def analyze(text):
    findings = []
    for n, line in enumerate(text.splitlines(), 1):
        s = line.strip()
        if "loadstring(" in s:
            findings.append(f"Línea {n}: loadstring ejecuta texto dinámico; revisa su origen.")
        if "while true do" in s and "task.wait" not in s and "wait(" not in s:
            findings.append(f"Línea {n}: bucle sin espera; puede congelar el cliente.")
        if "TODO" in s or "FIXME" in s:
            findings.append(f"Línea {n}: pendiente TODO/FIXME.")
    return "ANÁLISIS ESTÁTICO; el archivo no fue ejecutado.\n" + ("\n".join(findings) if findings else "No se detectaron patrones básicos. Esto no garantiza que sea seguro o correcto.")

def unpack_file(name, data):
    if len(data) > MAX_BYTES: raise ValueError("Máximo 2 MB.")
    if name.lower().endswith(".zip"):
        out, total = [], 0
        with zipfile.ZipFile(io.BytesIO(data)) as z:
            items = [i for i in z.infolist() if not i.is_dir()]
            if len(items) > 30: raise ValueError("Máximo 30 archivos en el ZIP.")
            for i in items:
                p = i.filename.replace("\\", "/")
                if p.startswith("/") or ".." in p.split("/"): raise ValueError("Ruta no segura dentro del ZIP.")
                if not p.lower().endswith((".lua", ".luau", ".txt")): continue
                total += i.file_size
                if total > MAX_BYTES: raise ValueError("El contenido supera 2 MB.")
                out.append((p, z.read(i).decode("utf-8", "replace")))
        if not out: raise ValueError("El ZIP no contiene archivos Lua/Luau/TXT.")
        return out
    if not name.lower().endswith((".lua", ".luau", ".txt")): raise ValueError("Usa .lua, .luau, .txt o .zip.")
    return [(name, data.decode("utf-8", "replace"))]

class MakerModal(discord.ui.Modal, title="Crear script VΛLTRIX"):
    game = discord.ui.TextInput(label="Tu experiencia propia", max_length=80)
    goal = discord.ui.TextInput(label="¿Qué quieres que haga?", style=discord.TextStyle.paragraph, max_length=500)
    features = discord.ui.TextInput(label="Funciones que debe incluir", style=discord.TextStyle.paragraph, max_length=500, required=False)
    style = discord.ui.TextInput(label="Estilo visual", max_length=100, required=False)
    notes = discord.ui.TextInput(label="Detalles extra", style=discord.TextStyle.paragraph, max_length=400, required=False)
    async def on_submit(self, interaction):
        script = build_luau(str(self.game), str(self.goal), str(self.features), str(self.style), str(self.notes))
        f = discord.File(io.BytesIO(script.encode()), filename="VALTRIX_script.luau")
        await interaction.response.send_message("Plantilla generada. Pruébala primero en Roblox Studio.", file=f, ephemeral=True)

class Panel(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)
    @discord.ui.button(label="Crear mi script", style=discord.ButtonStyle.danger, emoji="🔥", custom_id="valtrix:create")
    async def create(self, interaction, button):
        await interaction.response.send_modal(MakerModal())
    @discord.ui.button(label="Ayuda", style=discord.ButtonStyle.secondary, emoji="ℹ️", custom_id="valtrix:help")
    async def help(self, interaction, button):
        await interaction.response.send_message(SAFE + " La compatibilidad con Delta es orientativa; Roblox Studio es el entorno recomendado.", ephemeral=True)

class Bot(commands.Bot):
    async def setup_hook(self):
        self.add_view(Panel())
        await self.tree.sync()

bot = Bot(command_prefix="!", intents=discord.Intents.default())

@bot.event
async def on_ready():
    print(f"VΛLTRIX EXPLOITS conectado como {bot.user}")

@bot.tree.command(name="panel", description="Abre el generador VΛLTRIX")
async def panel(interaction: discord.Interaction):
    e = discord.Embed(title="🔥 VΛLTRIX EXPLOITS", description="Generador Lua/Luau para tus propias experiencias. Gratis para todos.", color=discord.Color.from_rgb(190, 25, 42))
    e.add_field(name="Generador", value="Pulsa Crear mi script y completa el formulario.", inline=False)
    e.add_field(name="Analizador", value="Usa /analizar para revisar archivos sin ejecutarlos.", inline=False)
    e.set_footer(text="VΛLTRIX • Negro + rojo")
    await interaction.response.send_message(embed=e, view=Panel())

@bot.tree.command(name="analizar", description="Analiza archivos Lua/Luau/TXT/ZIP sin ejecutarlos")
async def analizar(interaction: discord.Interaction, archivo: discord.Attachment):
    await interaction.response.defer(ephemeral=True, thinking=True)
    try:
        data = await archivo.read()
        files = unpack_file(archivo.filename, data)
        report = "\n\n".join("ARCHIVO: " + n + "\n" + analyze(t) for n, t in files)
        f = discord.File(io.BytesIO(report.encode()), filename="reporte_valtrix.txt")
        await interaction.followup.send("Análisis terminado. No ejecuté el archivo.", file=f, ephemeral=True)
    except (ValueError, zipfile.BadZipFile) as ex:
        await interaction.followup.send("No se pudo analizar: " + str(ex), ephemeral=True)

@bot.tree.command(name="ayuda", description="Muestra los comandos del bot")
async def ayuda(interaction: discord.Interaction):
    await interaction.response.send_message("**Comandos:** /panel, /analizar, /ayuda\n\n" + SAFE, ephemeral=True)

if not TOKEN:
    raise RuntimeError("Configura DISCORD_TOKEN en las variables de Railway.")
bot.run(TOKEN)
