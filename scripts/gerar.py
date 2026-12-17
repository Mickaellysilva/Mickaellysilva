#!/usr/bin/env python3
"""Gera os cartões SVG do perfil. Com GITHUB_TOKEN, a grade usa suas contribuições reais."""
import json, os, random, urllib.request, datetime
from pathlib import Path
from xml.sax.saxutils import escape

USUARIO = "Mickaellysilva"
OUT = Path(__file__).resolve().parent.parent / "assets"
BG, CARD, LINE, TXT, MUTED, BLUE = "#1e1c19", "#27231f", "#37332d", "#f1ede6", "#aba59b", "#c4a7f0"
SERIF, SANS = "Georgia,'Times New Roman',serif", "-apple-system,'Segoe UI',Helvetica,Arial,sans-serif"

def t(x, y, s, size=14, fill=TXT, font=SANS, extra=""):
    return f'<text x="{x}" y="{y}" font-family="{font}" font-size="{size}" fill="{fill}" {extra}>{escape(s)}</text>'

def rect(x, y, w, h, fill, r=12, stroke=LINE, extra=""):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}" stroke="{stroke}" {extra}/>'

def salvar(nome, w, h, corpo):
    (OUT / nome).write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">'
                            f'{rect(.5, .5, w-1, h-1, BG, 14)}{corpo}</svg>', encoding="utf-8")

def titulo(nome, sub):
    return f'<circle cx="38" cy="41" r="5" fill="{BLUE}"/>' + t(52, 48, nome, 23, font=SERIF) + t(34, 72, sub, 13, MUTED)

def contribuicoes():
    token = os.environ.get("GITHUB_TOKEN")
    if not token:
        return None
    q = """query($u:String!){user(login:$u){contributionsCollection{contributionCalendar{
           weeks{contributionDays{date contributionCount contributionLevel}}}}}}"""
    req = urllib.request.Request("https://api.github.com/graphql",
          json.dumps({"query": q, "variables": {"u": USUARIO}}).encode(),
          {"Authorization": f"bearer {token}"})
    with urllib.request.urlopen(req, timeout=30) as r:
        data = json.load(r)
    return data["data"]["user"]["contributionsCollection"]["contributionCalendar"]["weeks"]
    
def sequencia(semanas):
    dias = [d for s in semanas for d in s["contributionDays"]]
    # hoje ainda sem commit não quebra a sequência
    if dias and dias[-1]["contributionCount"] == 0:
        dias.pop()
    n = 0
    for d in reversed(dias):
        if d["contributionCount"] == 0:
            break
        n += 1
    return n

def coruja():
    return (f'<path d="M-20-14 L-18-30 L-7-21 Q0-24 7-21 L18-30 L20-14 Q26 2 18 16 Q0 28-18 16 Q-26 2-20-14Z" fill="#6f665b"/>'
            '<ellipse cx="0" cy="9" rx="13" ry="13" fill="#f1ede6"/>'
            f'<g fill="#fff" stroke="{BLUE}" stroke-width="3"><circle cx="-9" cy="-8" r="9"/><circle cx="9" cy="-8" r="9"/></g>'
            '<g fill="#14161f"><circle cx="-8" cy="-8" r="4"><animate attributeName="r" values="4;4;.6;4" keyTimes="0;.9;.95;1" dur="4s" repeatCount="indefinite"/></circle>'
            '<circle cx="8" cy="-8" r="4"><animate attributeName="r" values="4;4;.6;4" keyTimes="0;.9;.95;1" dur="4s" repeatCount="indefinite"/></circle></g>'
            '<path d="M-4 0 L4 0 L0 7Z" fill="#e8a94a"/><path d="M-9 23v5M-4 24v5M4 24v5M9 23v5" stroke="#e8a94a" stroke-width="2.5"/>')

NIVEIS = {"NONE": 0, "FIRST_QUARTILE": 1, "SECOND_QUARTILE": 2, "THIRD_QUARTILE": 3, "FOURTH_QUARTILE": 4}

def cabecalho():
    semanas = contribuicoes()
    b = t(34, 52, "Olá, eu sou Mickaelly Silva", 14, MUTED)
    b += t(34, 90, "Ciência da Computação | Engenharia de Software", 25, font=SERIF)
    b += t(34, 124, "Backend • Java • SQL | Python & IA", 25, font=SERIF)
    b += t(34, 160, "Curiosidade de coruja, constância de commit.", 24, BLUE, SERIF, 'font-style="italic"')
    b += t(34, 188, "Construindo projetos, um bloco lilás de cada vez", 14, MUTED)
    cores = ["#2b2824", "#362c47", "#584580", "#8a6cbc", "#c4a7f0"]
    X0, Y0, P, S = 33, 214, 15, 12
    if semanas:
        for col, semana in enumerate(semanas[-53:]):
            for lin, d in enumerate(semana["contributionDays"]):
                nivel = NIVEIS.get(d["contributionLevel"], 0)
                b += f'<rect x="{X0+col*P}" y="{Y0+lin*P}" width="{S}" height="{S}" rx="2" fill="{cores[nivel]}"/>'
        n = sequencia(semanas)
        legenda = f"Sequência atual: {n} dia{'s' if n != 1 else ''}"
    else:
        rnd = random.Random(7)
        for col in range(53):
            for lin in range(7):
                nivel = rnd.choices(range(5), [70, 10, 10, 6, 4])[0]
                b += f'<rect x="{X0+col*P}" y="{Y0+lin*P}" width="{S}" height="{S}" rx="2" fill="{cores[nivel]}"/>'
        legenda = "Rastreador de sequência · aguardando a primeira atualização"
    b += t(34, 346, legenda, 13, BLUE)
    b += (f'<g><animateTransform attributeName="transform" type="translate" values="60 266;780 266;60 266" dur="24s" repeatCount="indefinite"/>'
          f'<g>{coruja()}<animateTransform attributeName="transform" type="translate" values="0 0;0 -9;0 0" dur="1.2s" repeatCount="indefinite"/></g></g>')
    salvar("cabecalho.svg", 860, 366, b)

def impacto():
    b = titulo("Impacto", "Números da minha jornada até aqui")
    itens = [("12 meses", "Imersão Java iRede", "3 de imersão + 9 de capacitação"),
             ("7", "certificados e cursos", "IBM · Google · IFRS e mais"),
             ("16", "requisitos funcionais", "SRS do Jornada+ (IEEE 830)"),
             ("4", "projetos", "Java · Python · produto")]
    for i, (n, a, c) in enumerate(itens):
        x = 34 + i*200
        b += rect(x, 94, 190, 112, CARD) + t(x+14, 136, n, 30, BLUE, extra='font-weight="bold"')
        b += t(x+14, 164, a, 14) + t(x+14, 186, c, 10.5, MUTED)
    salvar("impacto.svg", 860, 232, b)

def como():
    b = titulo("Como eu trabalho", "Do problema ao sistema funcionando")
    b += rect(34, 92, 792, 96, CARD, stroke="none")
    b += t(58, 132, "Primeiro entendo o problema,", 22, font=SERIF, extra='font-style="italic"')
    b += (f'<text x="58" y="166" font-family="{SERIF}" font-size="22" font-style="italic" fill="{TXT}">depois escrevo o código que ele '
          f'<tspan fill="{BLUE}">realmente pede.</tspan></text>')
    passos = [("Entender", "Quem usa, qual é a", "dor e quais as regras"),
              ("Especificar", "Requisitos claros", "antes da primeira linha"),
              ("Construir", "Java, Python e SQL,", "começando pelo MVP"),
              ("Testar", "Testes, ajustes e o", "que vem na versão 2")]
    b += f'<path d="M60 276H800" stroke="{BLUE}" stroke-dasharray="6 6"/>'
    for i, (n, a, c) in enumerate(passos):
        x = 34 + i*201
        b += rect(x, 212, 189, 128, CARD) + f'<circle cx="{x+27}" cy="245" r="14" fill="{BLUE}"/>'
        b += t(x+27, 250, str(i+1), 14, BG, extra='text-anchor="middle" font-weight="bold"')
        b += t(x+49, 251, n, 17, font=SERIF) + t(x+14, 296, a, 12, MUTED) + t(x+14, 316, c, 12, MUTED)
    salvar("como-trabalho.svg", 860, 366, b)

def projetos():
    salvar("projetos-titulo.svg", 860, 92, titulo("Projetos selecionados", "Coisas que especifiquei e construí"))
    ps = [("jornada", "Jornada+", "Requisitos", ["Controle de ponto, jornada e horas extras", "para pequenas empresas. Em planejamento,", "com SRS documentado."], "IEEE 830 · MVP"),
          ("roteiro", "Gerador de roteiros", "IA · em andamento", ["Transforma ideias soltas em roteiros de", "vídeos curtos: gancho, desenvolvimento", "e chamada para ação."], "Python · LLM · testes automatizados"),
          ("tecnomanut", "TecnoManut", "IFCE", ["Sistema de Ordem de Serviço para uma", "empresa de serviços técnicos, aplicando", "orientação a objetos."], "Java · POO"),
          ("ponto", "Ponto eletrônico", "Em equipe · iRede", ["MVP de ponto eletrônico construído em", "equipe durante a Imersão de", "Desenvolvimento Java."], "Java · MVP")]
    for slug, nome, selo, linhas, stack in ps:
        b = t(22, 40, nome, 21, font=SERIF) + rect(22, 54, len(selo)*7+22, 23, CARD, 11, "none")
        b += t(33, 70, selo, 11.5, BLUE, extra='font-weight="bold"')
        b += "".join(t(22, 105+i*20, l, 13.5, MUTED) for i, l in enumerate(linhas))
        b += t(22, 180, stack, 12, extra='font-weight="bold"')
        salvar(f"projeto-{slug}.svg", 420, 202, b)

def experiencia():
    b = titulo("Experiência", "De primeiros passos em Java a projetos com IA, um voo de cada vez")
    marcos = [("ago 2025", "Programação Java I", "IFRS"), ("out 2025", "Sistema TecnoManut", "IFCE"),
              ("mai–jun 2026", "Full Stack e Eng. de Software", "IEL · IBM"), ("out 2026", "Jornada+ e gerador com IA", "Projetos"),
              ("nov 2026", "Imersão Java concluída", "iRede · Análise de Dados Google")]
    pts = [(70, 370), (230, 320), (400, 260), (580, 200), (770, 150)]
    caminho = "M70 370 C150 370 150 320 230 320 S320 260 400 260 S500 200 580 200 S690 150 770 150"
    b += f'<path d="{caminho}" fill="none" stroke="{BLUE}" stroke-width="2" stroke-dasharray="3 8"/>'
    for i, ((x, y), (data, nome, onde)) in enumerate(zip(pts, marcos)):
        anc, tx = ("start", 34) if i == 0 else ("end", 826) if i == 4 else ("middle", x)
        e = f'text-anchor="{anc}"'
        b += f'<circle cx="{x}" cy="{y}" r="6" fill="{BLUE}"/>'
        b += t(tx, y-52, data, 12, BLUE, extra=e) + t(tx, y-34, nome, 13.5, font=SERIF, extra=e+' font-weight="bold"') + t(tx, y-18, onde, 11, MUTED, extra=e)
    b += f'<g>{coruja()}<animateMotion dur="14s" repeatCount="indefinite" path="{caminho}"/></g>'
    b += f'<path d="M34 408H826" stroke="{LINE}"/>' + t(34, 434, "Também: Ciência da Computação no IFCE Iguatu · Programa Residência em TIC 20 · IA generativa (DIO)", 12, MUTED)
    salvar("experiencia.svg", 860, 456, b)

def conectar():
    def botao(rotulo):
        return rect(610, 100, 216, 44, BLUE, 22, "none") + t(718, 127, rotulo, 14, BG, extra='text-anchor="middle" font-weight="bold"')
    b = titulo("Vamos nos conectar", "Aberta a conversas sobre backend, IA e oportunidades de estágio")
    b += f'<circle cx="72" cy="122" r="36" fill="{BLUE}"/>' + t(72, 131, "MS", 25, BG, extra='text-anchor="middle" font-weight="bold"')
    b += t(126, 118, "Mickaelly Silva", 22, font=SERIF) + t(126, 142, "Backend • Java • SQL | IA", 13, MUTED) + botao("Conectar no LinkedIn →")
    salvar("linkedin.svg", 860, 178, b)
    b = titulo("Currículo Lattes", "Formação, certificados e produção acadêmica")
    b += t(34, 127, "Minha trajetória acadêmica em detalhes.", 18, font=SERIF) + botao("Ver currículo →")
    salvar("lattes.svg", 860, 178, b)

if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    cabecalho()
