import discord
from discord.ext import commands

# =========================
# CONFIG
# =========================
intents = discord.Intents.default()
intents.message_content = True
intents.members = True

bot = commands.Bot(command_prefix="!", intents=intents)

avaliacoes = {}

CANAIS_PERMITIDOS = [
    1492609754349047819,
    1492924797657813012,
    1494423000303272057,
    1494423024001355797,
    1502289062067830954,
    1482429481858634009,
    1491599870107324578,
    1047553559488626758,
    1502760967568756786
]

# =========================
# 🚁 TRAJETOS (NOVO)
# =========================
TRAJETOS = {
    "bone": "1 Bone County - Posto de gasolina⛽",
    "flinty": "2 Flinty County - Floresta 🌲",
    "sf": "3 San Fierro - Aeroporto de Campinas ✈️",
    "lv": "4 Las Venturas - Aeroporto de guarulhos ✈️"
}

INFRACOES = {

    "errar": ("Aluno cometeu um erro leve de trajeto: ", 2),
    "bateu": ("Bateu ou raspou o helicóptero:", 1),
    "cinto": ("Não usou o cinto de segurança:", 1),
    "regimento": ("Errou a pergunta do regimento:", 1),
    "autorizacao": ("Inicou sem autorização do instrutor:", 2),
    "reparar": ("Não reparou o helicóptero:", 2),
    "tempo": ("Ultrapassou o tempo limite de 02:00 minutos", 2),
    "trancar": ("Não trancou o helicóptero:", 2),
    "destruiu": ("Destruiu o helicóptero:", 5),
    "percurso": ("Perdeu o percurso totalmente:", 5),
    "velocidade": ("Velocidade abaixo de 80km/h por muito tempo:", 1)
}

@bot.command()
async def falar(ctx, *, mensagem):
    await ctx.message.delete()  # apaga o comando da pessoa
    await ctx.send(mensagem)
# =========================
@bot.check
async def global_check(ctx):
    return ctx.channel.id in CANAIS_PERMITIDOS

# =========================
async def apagar_comando(ctx):
    if ctx.message and ctx.message.author != bot.user:
        try:
            await ctx.message.delete()
        except:
            pass

# =========================
def tem_avaliacao():
    async def predicate(ctx):
        if ctx.author.id not in avaliacoes:
            await ctx.send("❌ Inicie uma avaliação primeiro.", delete_after=5)
            return False
        return True
    return commands.check(predicate)

# =========================
# 🧹 LIMPAR
# =========================
@bot.command()
@commands.has_permissions(manage_messages=True)
async def limpar(ctx, quantidade: int = 100):
    await apagar_comando(ctx)

    deleted = await ctx.channel.purge(limit=quantidade, check=lambda m: m.author == bot.user)
    await ctx.send(f"🤖🧹 Obrigado Helicóptero!🚁❤ {len(deleted)} mensagens apagadas.", delete_after=3)

@bot.command()
@commands.has_permissions(manage_messages=True)
async def limpartudo(ctx, quantidade: int = 420):
    await apagar_comando(ctx)

    deleted = await ctx.channel.purge(limit=quantidade)
    await ctx.send(f"🧹 {len(deleted)} mensagens apagadas TKS Hlicóptero!🚁❤", delete_after=3)
# =========================
# 👤 SELEÇÃO ALUNO + TRAJETO (NOVO FLUXO)

# ==================================================
# =========================
class SelectInstrutor(discord.ui.UserSelect):
    def __init__(self, membro, trajeto):
        super().__init__(placeholder="👨‍✈️ Selecione o instrutor")
        self.membro = membro
        self.trajeto = trajeto

    async def callback(self, interaction: discord.Interaction):
        instrutor = self.values[0]



        avaliacoes[interaction.user.id] = {
            "aluno": self.membro,
            "trajeto": self.trajeto,
            "instrutor": instrutor,
            "pontos": 20,
            "erros": [],
            "coringa_usado": False,
            "historico_trajetos": [self.trajeto],
            "infra_por_trajeto": {
                self.trajeto: []
            }
        }

        embed = discord.Embed(
            title="🚁 AVALIAÇÃO INICIADA",
            color=discord.Color.green()
        )

        embed.add_field(name="👨🏻‍🎓 Aluno", value=self.membro.mention, inline=False)
        embed.add_field(name="👨🏼‍✈️ Instrutor", value=instrutor.mention, inline=False)
        embed.add_field(name="🗺️ Trajeto", value=self.trajeto, inline=False)

        await interaction.response.send_message(embed=embed)


class SelectTrajeto(discord.ui.Select):
    def __init__(self, membro):
        self.membro = membro

        options = [
            discord.SelectOption(label="1 Bone County - Posto de gasolina⛽", value="bone"),
            discord.SelectOption(label="2 Flinty County - Floresta 🌲 ", value="flinty"),
            discord.SelectOption(label="3 San Fierro - ✈", value="sf"),
            discord.SelectOption(label="4 Las Venturas - 🏥", value="lv"),
        ]

        super().__init__(
            placeholder="🗺️ Escolha o trajeto",
            options=options
        )

    async def callback(self, interaction: discord.Interaction):
        try:
            trajeto_key = self.values[0]
            trajeto = TRAJETOS[trajeto_key]

            view = discord.ui.View(timeout=60)
            view.add_item(SelectInstrutor(self.membro, trajeto))

            await interaction.response.send_message(
                "👨‍✈️ Agora selecione o instrutor:",
                view=view,
                ephemeral=True
            )

        except Exception as e:
            print("ERRO SelectTrajeto:", e)

class SelectAluno(discord.ui.UserSelect):
    def __init__(self):
        super().__init__(
            placeholder="Selecione o aluno",
            min_values=1,
            max_values=1
        )

    async def callback(self, interaction: discord.Interaction):
        try:
            membro = self.values[0]

            view = discord.ui.View(timeout=60)
            view.add_item(SelectTrajeto(membro))

            await interaction.response.send_message(
                "🗺️ Escolha o trajeto:",
                view=view,
                ephemeral=True
            )

        except Exception as e:
            print("ERRO SelectAluno:", e)

            if not interaction.response.is_done():
                await interaction.response.send_message(
                    "❌ Erro ao selecionar aluno.",
                    ephemeral=True
                )

# =========================
class PainelInicial(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)

    @discord.ui.button(label="🚁 INICIAR AVALIAÇÃO DO ALUNO 📝", style=discord.ButtonStyle.success)
    async def iniciar(self, interaction: discord.Interaction, button: discord.ui.Button):
        view = discord.ui.View(timeout=60)
        view.add_item(SelectAluno())

        await interaction.response.send_message(
            "👤 SELECIONE O ALUNO SER AVALIADO:",
            view=view,
            ephemeral=True
        )

# =========================
@bot.command()
async def painel(ctx):
    await apagar_comando(ctx)

    embed = discord.Embed(
        title="🦅 SISTEMA DE AVALIAÇÃO PARA PILOTO DE REGATE AÉREO 🚁",
        description=(
            "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
            "🚁 **GERENCIAR AVALIAÇÕES DOS ALUNOS**\n"
            "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n\n"
            "📊 Sistema profissional de avaliação\n"
            "🎯 Controle de desempenho do aluno durante o exame\n"
            "🗺️ Todos os trajetos e regras\n\n"
            "inicie a avaliação e em seguida escolha o aluno, depois o trajeto e o instrutor!\n"
            "Depois vá digitando os comandos para aplicar penalidades e finalizar a avaliação.\n\n"
            "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
            "👇 Clique para iniciar avaliação"
        ),
        color=discord.Color.dark_blue()
    )
    embed.set_thumbnail(url="https://images-ext-1.discordapp.net/external/RKGrgkRLcrY5cv-FOlDwNwXnkK4eSy05Ivi1Q0IjjUA/https/i.imgur.com/i83PyRq.png?format=webp&quality=lossless")


    await ctx.send(embed=embed, view=PainelInicial())

# =========================
@bot.command(name="mudartrajeto")
@tem_avaliacao()
async def mudartrajeto(ctx, numero: int = None):

    await apagar_comando(ctx)

    if numero is None:
        return await ctx.send("!mudartrajeto 1, 2, 3 ou 4")

    mapa = {
        1: TRAJETOS["bone"],
        2: TRAJETOS["flinty"],
        3: TRAJETOS["sf"],
        4: TRAJETOS["lv"]
    }

    if numero not in mapa:
        return await ctx.send("❌ Número inválido.")

    dados = avaliacoes[ctx.author.id]

    novo_trajeto = mapa[numero]

    # evita repetir o mesmo trajeto seguido
    if dados["trajeto"] == novo_trajeto:
        return await ctx.send("❌ Esse trajeto já está ativo.")

    # altera trajeto atual
    dados["trajeto"] = novo_trajeto
    if novo_trajeto not in dados["infra_por_trajeto"]:
    
         dados["infra_por_trajeto"][novo_trajeto] = []

    # salva no histórico
    dados["historico_trajetos"].append(novo_trajeto)

    await ctx.send(f"🔁 **TRAJETO ALTERADO** ✅(Qualquer infração agora será colocada no novo trajeto selecionado):\n{novo_trajeto}")
# =========================
# CORINGA (SEU ORIGINAL MANTIDO)
# =========================
@bot.command()
@tem_avaliacao()
async def coringapositivo(ctx):
    await apagar_comando(ctx)
    dados = avaliacoes[ctx.author.id]
    if dados["coringa_usado"]:
        return await ctx.send("❌ Coringa já foi utilizado.", delete_after=5)
    dados["coringa_usado"] = True
    dados["pontos"] += 1
    await ctx.send(f"🃏 {dados['aluno'].mention} **GANHOU +1 PONTO!**")

@bot.command()
@tem_avaliacao()
async def coringanegativo(ctx):
    await apagar_comando(ctx)
    dados = avaliacoes[ctx.author.id]
    if dados["coringa_usado"]:
        return await ctx.send("❌ Coringa já foi utilizado.", delete_after=5)
    dados["coringa_usado"] = True
    dados["pontos"] += 5
    await ctx.send(f"🃏 O ALUNO {dados['aluno'].mention} **ATIVOU A CARTA E GANHOU +5 PONTOS!**")

# =========================
async def aplicar(ctx, chave):
   # await apagar_comando(ctx)

    dados = avaliacoes[ctx.author.id]
    nome, valor = INFRACOES[chave]

    # 🔻 tira pontos
    dados["pontos"] -= valor

    # plural correto infração
    pontos_txt = "ponto" if valor == 1 else "pontos"

    dados["erros"].append(f"{nome} - {valor} {pontos_txt}")
    trajeto_atual = dados["trajeto"]

    if trajeto_atual not in dados["infra_por_trajeto"]:

        dados["infra_por_trajeto"][trajeto_atual] = []

    dados["infra_por_trajeto"][trajeto_atual].append(nome)
    mensagem_extra = ""

    # 🚨 REPROVAÇÃO AUTOMÁTICA COM 8 OU MENOS
    if dados["pontos"] <= 8:
        mensagem_extra += (
            "\n```diff\n"
            "- ❌ ALUNO REPROVADO: Pontuação igual ou inferior a 8\n"
            "```"
        )

    # ✅ CHEGOU EM 10
    elif dados["pontos"] == 10:
        mensagem_extra += (
            "\n```fix\n"
            "⚠️ ALUNO ATINGIU A PONTUAÇÃO MÍNIMA PARA APROVAÇÃO\n"
            "```"
        )

    # ⚠️ ENTRE 9 PONTOS
    elif dados["pontos"] < 10:

        # ❌ JÁ USOU CORINGA = REPROVADO
        if dados["coringa_usado"]:
            mensagem_extra += (
                "\n```diff\n"
                "- ❌ ALUNO REPROVADO: O MESMO JÁ UTILIZOU A CARTA CORINGA\n"
                "```"
            )

        # 🎴 NÃO USOU CORINGA = GANHA +1 AUTOMÁTICO
        else:
            dados["pontos"] += 1
            dados["coringa_usado"] = True

            mensagem_extra += (
                "\n```fix\n"
                "⚠️ PONTUAÇÃO ABAIXO DE 10, CORINGA ATIVADO (+1 ponto)\n"
                "```"
            )

    # ✅ TEXTO BONITO DOS PONTOS
    pontos_restantes = "ponto restante" if dados["pontos"] == 1 else "pontos restantes"

    # 📊 EMBED
    embed = discord.Embed(
        title="⚠️ INFRAÇÃO REGISTRADA",
        color=discord.Color.orange()
    )

    embed.add_field(
        name="👨‍✈️ ALUNO",
        value=dados['aluno'].mention,
        inline=False
    )

    lista_erros = "\n".join(f"• {erro}" for erro in dados["erros"])

    embed.add_field(
        name="📉 INFRAÇÕES REGISTRADAS",
        value=lista_erros,
        inline=False
    )

    embed.add_field(
        name="🎯 PONTUAÇÃO",
        value=f"{dados['pontos']} {pontos_restantes}",
        inline=False
    )

    if mensagem_extra:
        embed.add_field(
            name="📢 SISTEMA",
            value=mensagem_extra,
            inline=False
        )

    await ctx.send(embed=embed)
# =========================
# CORREÇÃO DOS COMANDOS ⚠️ (IMPORTANTE)
# =========================
def criar_comando(nome):

    if bot.get_command(nome):
        bot.remove_command(nome)

    async def comando(ctx):
        await aplicar(ctx, nome)

    comando = tem_avaliacao()(comando)
    bot.command(name=nome)(comando)

for nome_cmd in INFRACOES.keys():
    criar_comando(nome_cmd)
# =========================
@bot.command()
@tem_avaliacao()
async def status(ctx):
    await apagar_comando(ctx)

    dados = avaliacoes[ctx.author.id]

    erros = "\n".join(f"• {e}" for e in dados["erros"]) or "Nenhuma"

    historico_formatado = ""

    for trajeto, infra in dados["infra_por_trajeto"].items():
        if infra:
            lista = " | " + ", ".join(infra)
        else:
            lista = " | Nenhuma infração"

        historico_formatado += f"🗺️ {trajeto}{lista}\n"

    embed = discord.Embed(
        title="📊 STATUS ATUAL DA AVALIAÇÃO 📝",
        color=discord.Color.blue()
    )

    embed.add_field(name="👨🏻‍🎓 Aluno", value=dados["aluno"].mention, inline=False)
    embed.add_field(name="🗺️ Trajeto Atual", value=dados["trajeto"], inline=False)
    embed.add_field(name="🎯 Pontos", value=dados["pontos"], inline=False)
    embed.add_field(name="📉 Infrações", value=erros, inline=False)
    embed.add_field(name="🧠 Histórico de Trajetos", value=historico_formatado, inline=False)

    await ctx.send(embed=embed)
# =========================
@bot.command()
@tem_avaliacao()
async def finalizar(ctx):
    await apagar_comando(ctx)

    dados = avaliacoes[ctx.author.id]

    resultado = "✅  **ALUNO APROVADO!**  🎉" if dados["pontos"] >= 10 else "❌  **ALUNO REPROVADO!**"

    coringa_status = "O ALUNO FEZ O USO DA CARTA! ✅🃏" if dados["coringa_usado"] else "O ALUNO NÃO FEZ O USO DA CARTA ❌"

    # ✅ NOVO: total de infrações
    total_infracoes = len(dados["erros"])

    # ✅ NOVO: lista de infrações (ou nenhuma)
    lista_erros = "\n".join(f"• {e}" for e in dados["erros"]) or "Nenhuma infração"

    historico_formatado = ""

    for trajeto, infra in dados["infra_por_trajeto"].items():
        if infra:
          lista = " | " + ", ".join(infra)
        else:
            lista = " | Nenhuma infração"
    historico_formatado += f"🗺️ {trajeto}{lista}\n"

    embed = discord.Embed(
        title="🏁 RESULTADO FINAL DA AVALIAÇÃO DO ALUNO 📝",
        description=(
            "━━━━━━━━━━━━━━━━━━━━━━\n"
            f"👨🏻‍🎓 ALUNO:    {dados['aluno'].mention}\n"
            "━━━━━━━━━━━━━━━━━━━━━━\n"
            f"👨‍✈️ INSTRUTOR RESPONSÁVEL:    {dados['instrutor'].mention}\n"
            "━━━━━━━━━━━━━━━━━━━━━━\n"
            f"🎯    PONTUAÇÃO FINAL:     {dados['pontos']} pontos\n"
            "━━━━━━━━━━━━━━━━━━━━━━\n"
            f"📌      RESULTADO:     {resultado}\n"
            "━━━━━━━━━━━━━━━━━━━━━━\n"
            f"🃏 CARTA CORINGA:      {coringa_status}\n"
            "━━━━━━━━━━━━━━━━━━━━━━\n"
        ),
        color=discord.Color.green() if dados["pontos"] >= 10 else discord.Color.red()
    )
    # ✅ NOVO CAMPO INFORMATIVO SOBRE INFRAÇÕES
    embed.add_field(
        name="📉 TOTAL DE INFRAÇÕES",
        value=f"{total_infracoes}",
        inline=False
    )
    embed.add_field(
        name="📋 DETALHAMENTO DAS INFRAÇÕES",
        value=lista_erros,
        inline=False
    )

    await ctx.send(embed=embed)

    del avaliacoes[ctx.author.id]
    
# =========================
# =========================
# 🔐 TOKEN SEGURO (.env)
# =========================

@bot.event
async def on_ready():
    print(f"BOT ONLINE 🚁✅: {bot.user}")

@bot.event
async def on_member_join(member):

    canal = bot.get_channel(1493647558864797726)

    if canal:
        await canal.send(
            f"👋 Bem-vindo {member.mention} ao servidor!"
        )

    print(f"{member.name} entrou no servidor.")


from dotenv import load_dotenv
import os

load_dotenv()

bot.run(os.getenv("TOKEN"))