import asyncio
import base64
import io
import urllib.parse
from pathlib import Path

import numpy as np
import qrcode
from PIL import Image, ImageEnhance, ImageOps
from playwright.async_api import async_playwright
from pypdf import PdfReader, PdfWriter

ROOT = Path('/dev-server')
OUT = Path('/mnt/documents/curriculo-executivo-rafael-ninno-muniz-PT_v3.pdf')
WORK = Path('/tmp/cv-executivo-v3')
WORK.mkdir(parents=True, exist_ok=True)

BG = (11, 18, 20)
BLUE = '#38bdf8'
DEEP_BLUE = '#0284c7'


def data_uri(image: Image.Image, fmt: str = 'PNG') -> str:
    buf = io.BytesIO()
    image.save(buf, fmt, quality=94) if fmt == 'JPEG' else image.save(buf, fmt)
    mime = 'image/jpeg' if fmt == 'JPEG' else 'image/png'
    return f'data:{mime};base64,' + base64.b64encode(buf.getvalue()).decode()


def make_header() -> str:
    """Blue graphene artwork, precomposed to avoid CSS mask seams or text fragments."""
    width, height = 1240, 340
    crop = Image.open(ROOT / 'src/assets/social-cover.jpg').convert('RGB').crop((780, 0, 1200, 275))
    crop = crop.resize((700, height), Image.Resampling.LANCZOS)
    gray = ImageEnhance.Contrast(crop.convert('L')).enhance(1.12)
    blue_crop = ImageOps.colorize(gray, black=BG, mid=(2, 132, 199), white=(186, 230, 253))
    blue_crop = ImageEnhance.Brightness(blue_crop).enhance(0.92)

    canvas = Image.new('RGB', (width, height), BG)
    x0 = width - 700
    xs = np.linspace(0, 1, 700)
    ys = np.linspace(0, 1, height)
    smooth = lambda t: t * t * (3 - 2 * t)
    horizontal = smooth(np.clip(xs / 0.82, 0, 1))
    vertical = smooth(np.clip((1 - ys) / 0.72, 0, 1))
    alpha = np.outer(vertical, horizontal) * 0.96
    arr = np.array(canvas).astype(float)
    src = np.array(blue_crop).astype(float)
    arr[:, x0:] = arr[:, x0:] * (1 - alpha[..., None]) + src * alpha[..., None]
    header = Image.fromarray(np.clip(arr, 0, 255).astype('uint8'), 'RGB')
    header.save(WORK / 'cabecalho-grafeno-azul.png')
    return data_uri(header, 'JPEG')


def make_qr() -> str:
    qr = qrcode.QRCode(version=None, error_correction=qrcode.constants.ERROR_CORRECT_M, box_size=12, border=2)
    qr.add_data('https://www.ninnomuniz.com')
    qr.make(fit=True)
    image = qr.make_image(fill_color='#0b1214', back_color='white').convert('RGB')
    return data_uri(image)


def svg(paths: str, cls: str = '') -> str:
    return f'<svg class="{cls}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{paths}</svg>'


ICONS = {
    'flame': svg('<path d="M12 22c4.4 0 7-2.8 7-6.6 0-3.1-1.8-5.5-4.7-8.4.1 2-1 3.4-2.1 4.1.2-3.8-1.8-6.8-4.5-9.1.2 3.9-2.7 6.3-2.7 10.3C5 18 8 22 12 22Z"/><path d="M9.5 17.2c0 1.7 1.1 2.8 2.6 2.8s2.6-1.1 2.6-2.8c0-1.4-.8-2.4-2.1-3.8-.2 1.2-.8 1.8-1.4 2.1-.2-1.1-.7-1.9-1.3-2.6-.1 1.5-.4 2.6-.4 4.3Z"/>'),
    'graphene': svg('<path d="m12 2 8 4.6v9.2L12 20.4l-8-4.6V6.6L12 2Z"/><path d="m4 6.6 8 4.6 8-4.6M12 11.2v9.2M8 4.3l8 4.6v4.6M16 4.3l-8 4.6v4.6"/>'),
    'scale': svg('<path d="M3 21V10l6 3V8l6 4V4h4v17H3Z"/><path d="M7 17h2M13 17h2M6 5l3-3M6 2h3v3"/>'),
    'strategy': svg('<circle cx="12" cy="12" r="8.5"/><circle cx="12" cy="12" r="4.5"/><circle cx="12" cy="12" r="1" fill="currentColor" stroke="none"/><path d="m15 9 5-5M16 4h4v4"/>'),
    'youtube': svg('<path d="M21 8.2a2.7 2.7 0 0 0-1.9-1.9C17.4 5.8 12 5.8 12 5.8s-5.4 0-7.1.5A2.7 2.7 0 0 0 3 8.2 28 28 0 0 0 2.6 12 28 28 0 0 0 3 15.8a2.7 2.7 0 0 0 1.9 1.9c1.7.5 7.1.5 7.1.5s5.4 0 7.1-.5a2.7 2.7 0 0 0 1.9-1.9 28 28 0 0 0 .4-3.8 28 28 0 0 0-.4-3.8Z"/><path d="m10 9 5 3-5 3V9Z" fill="currentColor" stroke="none"/>'),
    'linkedin': svg('<rect x="3" y="3" width="18" height="18" rx="3"/><path d="M8 10v7M8 7v.01M12 17v-4a3 3 0 0 1 6 0v4M12 10v7"/>'),
    'instagram': svg('<rect x="3" y="3" width="18" height="18" rx="5"/><circle cx="12" cy="12" r="4"/><circle cx="17.4" cy="6.6" r=".8" fill="currentColor" stroke="none"/>'),
    'research': svg('<path d="M4 4h6a3 3 0 0 1 3 3v13a3 3 0 0 0-3-3H4V4ZM20 4h-4a3 3 0 0 0-3 3v13a3 3 0 0 1 3-3h4V4Z"/><path d="M16.5 8h1M16.5 11h1"/>'),
    'mail': svg('<rect x="3" y="5" width="18" height="14" rx="2"/><path d="m3 7 9 6 9-6"/>'),
    'globe': svg('<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3a15 15 0 0 1 0 18M12 3a15 15 0 0 0 0 18"/>'),
    'whatsapp': svg('<path d="M20 11.6a8 8 0 0 1-11.8 7L4 20l1.4-4A8 8 0 1 1 20 11.6Z"/><path d="M8.5 8.2c.3-.5.7-.3.9.1l.8 1.8c.1.3 0 .5-.2.7l-.6.6c.7 1.5 1.8 2.5 3.3 3.2l.6-.7c.2-.2.5-.3.7-.2l1.8.8c.4.2.5.6.2 1-.6.8-1.5 1.1-2.5.9-3.4-.7-6-3.2-6.7-6.4-.2-.7.1-1.4.7-1.8Z"/>'),
}

hero = make_header()
qr = make_qr()
wa = 'https://wa.me/5543996926350?text=' + urllib.parse.quote('Olá Rafael, vim através do website! Gostaria de maiores informações sobre seus serviços.')

metrics = [
    ('70+', 'Consultorias e laudos técnicos industriais concluídos'),
    ('100+', 'Publicações científicas e relatórios técnicos executados'),
    ('14.5k+', 'Leituras e citações na comunidade científica mundial'),
    ('4 + 2', '4 Projetos em execução e 2 Usinas em operação'),
]
metrics_html = ''.join(f'<div class="metric"><strong>{value}</strong><span>{label}</span></div>' for value, label in metrics)

education = [
    ('Pós-Doutorado em Eng. de Produção e Sistemas Computacionais', 'UFF',
     'Inteligência computacional e modelagem preditiva de reatores.',
     'Otimização de usinas de pirólise via lógica fuzzy e controle avançado.'),
    ('Doutorado em Engenharia Elétrica', 'UFPA',
     'Indicadores de sustentabilidade energética e modelagem estocástica.',
     'Sistemas inteligentes aplicados à decisão em engenharia.'),
    ('Mestrado em Engenharia Elétrica — Fontes Renováveis', 'UFPA',
     'Soluções sustentáveis para sistemas isolados da Amazônia.',
     'Microrredes híbridas e aproveitamento energético da biomassa regional.'),
    ('Bacharel em Engenharia Elétrica — Sistemas de Energia', 'UFPA',
     'Conversão eletromecânica, termoelétrica e termoquímica de energia.',
     'Gaseificação de biomassa residual em comunidades isoladas.'),
]
education_html = ''.join(
    f'<article class="education"><h3>{title}</h3><div class="institution">{inst}</div>'
    f'<p>{line1}</p><p>{line2}</p></article>'
    for title, inst, line1, line2 in education
)

competencies = [
    ('flame', 'Termoquímica &amp; Carbonos', 'Pirólise, gaseificação, balanços de massa e energia, caracterização e carbonos precursores.'),
    ('graphene', 'Nanotecnologia &amp; Grafeno', 'Óxido de grafeno, esfoliação e suportes carbonáceos para catalisadores e baterias.'),
    ('scale', 'Engenharia &amp; Escalonamento', 'Plantas piloto, engenharia básica e executiva, EVTE, riscos de processo e comissionamento.'),
    ('strategy', 'Estratégia &amp; Governança de P&amp;D', 'Portfólio deep tech, institutos de pesquisa, equipes multidisciplinares e propriedade intelectual.'),
]
competencies_html = ''.join(
    f'<article class="competency"><div class="competency-icon">{ICONS[key]}</div><div><h3>{title}</h3><p>{text}</p></div></article>'
    for key, title, text in competencies
)

social = [
    ('youtube', 'YouTube', 'https://www.youtube.com/@ninnomuniz'),
    ('linkedin', 'LinkedIn', 'https://www.linkedin.com/in/rafaelmuniz/'),
    ('instagram', 'Instagram', 'https://www.instagram.com/munizrn/'),
    ('research', 'ResearchGate', 'https://www.researchgate.net/profile/Rafael-Muniz'),
]
social_html = ''.join(
    f'<a class="social" href="{url}" title="{label}" aria-label="{label}">{ICONS[key]}<span>{label}</span></a>'
    for key, label, url in social
)

html = f'''<!doctype html>
<html lang="pt-BR"><head><meta charset="utf-8"><title>Currículo Executivo — Rafael Ninno Muniz</title>
<style>
@page {{ size: A4; margin: 0; }}
* {{ box-sizing: border-box; margin: 0; padding: 0; }}
html, body {{ width: 210mm; height: 297mm; }}
body {{ background: #0b1214; color: #e6eef0; font-family: "Noto Sans", sans-serif; -webkit-print-color-adjust: exact; print-color-adjust: exact; }}
a {{ color: inherit; text-decoration: none; }}
.page {{ width: 210mm; height: 297mm; overflow: hidden; display: flex; flex-direction: column; }}
.hero {{ height: 46mm; flex: none; padding: 6mm 10mm 0; background: url('{hero}') center / 100% 100% no-repeat; }}
.eyebrow {{ color: {BLUE}; font-size: 9.5pt; font-weight: 700; letter-spacing: .22em; text-transform: uppercase; }}
h1 {{ margin-top: 2.7mm; font-size: 27pt; line-height: 1.08; letter-spacing: -.035em; font-weight: 750; }}
.credentials {{ margin-top: 1.7mm; color: #bae6fd; font-size: 11pt; font-weight: 600; }}
.lead {{ margin-top: 2.4mm; max-width: 156mm; color: #d4e2ea; font-size: 10pt; line-height: 1.4; }}
.content {{ flex: 1; min-height: 0; padding: 0 10mm 3mm; display: flex; flex-direction: column; }}
.metrics {{ position: relative; display: grid; grid-template-columns: repeat(4, 1fr); gap: 2.2mm; margin-top: -1mm; }}
.metric {{ min-height: 32mm; padding: 2.8mm 2.5mm; border: 1px solid #254357; border-radius: 2.6mm; background: #101c25; box-shadow: 0 2mm 5mm rgba(0,0,0,.18); }}
.metric strong {{ display: block; color: {BLUE}; font-size: 23pt; line-height: 1; letter-spacing: -.04em; }}
.metric span {{ display: block; margin-top: 1.8mm; color: #d4e2ea; font-size: 9pt; line-height: 1.32; }}
.section {{ flex: 1 1 auto; margin-top: 3mm; display: flex; flex-direction: column; }}
.section-title {{ display: flex; align-items: center; gap: 2.4mm; margin-bottom: 1.8mm; color: #7dd3fc; font-size: 9.5pt; font-weight: 750; letter-spacing: .07em; text-transform: uppercase; }}
.section-title::after {{ content: ''; height: 1px; flex: 1; background: linear-gradient(90deg, #24506b, transparent); }}
.leadership {{ flex: 1; display: grid; grid-template-columns: 1.08fr .92fr; gap: 2.4mm; }}
.role {{ position: relative; min-height: 35mm; padding: 3mm; border: 1px solid #213746; border-radius: 2.6mm; background: #10191f; display: flex; flex-direction: column; justify-content: center; }}
.role.featured {{ border-color: #25638a; background: linear-gradient(135deg, #102534, #10191f 70%); }}
.role h3 {{ font-size: 12pt; line-height: 1.18; }}
.role .subtitle {{ margin-top: 1mm; color: #7dd3fc; font-size: 9pt; line-height: 1.3; font-weight: 650; }}
.role p {{ margin-top: 1.6mm; color: #d4e2ea; font-size: 9pt; line-height: 1.37; }}
.role .partner {{ color: {BLUE}; font-weight: 750; }}
.education-grid {{ flex: 1; display: grid; grid-template-columns: 1fr 1fr; gap: 2.2mm; }}
.education {{ min-height: 30mm; padding: 2.2mm 2.6mm; border-left: 2px solid {DEEP_BLUE}; border-radius: 0 2.2mm 2.2mm 0; background: #10191f; display: flex; flex-direction: column; justify-content: center; }}
.education h3 {{ max-width: 82mm; font-size: 9.3pt; line-height: 1.25; }}
.education .institution {{ margin-top: .7mm; color: #7dd3fc; font-size: 8.5pt; font-weight: 700; letter-spacing: .08em; }}
.education p {{ margin-top: .7mm; color: #d4e2ea; font-size: 8.5pt; line-height: 1.3; }}
.competency-grid {{ flex: 1; display: grid; grid-template-columns: 1fr 1fr; gap: 2.2mm; }}
.competency {{ display: flex; align-items: center; gap: 2mm; min-height: 25mm; padding: 2.2mm 2.4mm; border: 1px solid #1e3442; border-radius: 2.3mm; background: #0f181e; }}
.competency-icon {{ flex: none; display: grid; place-items: center; width: 8mm; height: 8mm; border: 1px solid #28658b; border-radius: 2mm; color: {BLUE}; background: #112736; }}
.competency-icon svg {{ width: 5mm; height: 5mm; }}
.competency h3 {{ font-size: 9pt; line-height: 1.25; }}
.competency p {{ margin-top: .8mm; color: #d4e2ea; font-size: 8.5pt; line-height: 1.3; }}
.footer {{ flex: none; margin-top: auto; padding: 3mm 10mm 4mm; border-top: 1px solid #24404f; background: #0d171d; }}
.footer-grid {{ display: grid; grid-template-columns: .95fr 1.1fr 19mm; gap: 3mm; align-items: center; }}
.footer h2 {{ font-size: 11pt; line-height: 1.2; }}
.footer .reply {{ margin-top: 1mm; color: #9fb2bd; font-size: 8.5pt; }}
.socials {{ display: flex; gap: 1.5mm; margin-top: 2.2mm; }}
.social {{ display: flex; flex-direction: column; align-items: center; gap: .7mm; min-width: 14mm; color: #9ed9f7; font-size: 7pt; }}
.social svg {{ width: 4.4mm; height: 4.4mm; padding: .8mm; box-sizing: content-box; border: 1px solid #28516a; border-radius: 1.5mm; background: #11232f; }}
.contacts {{ display: flex; flex-direction: column; gap: 1.5mm; }}
.contact {{ display: flex; align-items: center; gap: 1.7mm; color: #c6d6de; font-size: 9pt; line-height: 1.2; }}
.contact svg {{ flex: none; width: 3.7mm; height: 3.7mm; color: {BLUE}; }}
.qr {{ display: block; text-align: center; color: #8fa6b3; font-size: 7.5pt; }}
.qr img {{ display: block; width: 18mm; height: 18mm; margin-bottom: 1mm; border: 1.2mm solid white; border-radius: 1.5mm; }}
</style></head>
<body><main class="page">
<header class="hero">
  <div class="eyebrow">Currículo Executivo · Pesquisa &amp; Inovação</div>
  <h1>Rafael Ninno Muniz</h1>
  <div class="credentials">PhD · Eng. · Diretor Técnico (CTO)</div>
  <p class="lead">Engenharia disruptiva, tecnologias sustentáveis e ciência de materiais para transformar resíduos em carbonos avançados, grafeno e novas plataformas industriais.</p>
</header>
<div class="content">
  <section class="metrics" aria-label="Métricas profissionais">{metrics_html}</section>
  <section class="section">
    <h2 class="section-title">Liderança Executiva &amp; P&amp;D Industrial</h2>
    <div class="leadership">
      <article class="role featured">
        <h3>TexGenera</h3>
        <div class="subtitle">Diretor Técnico (CTO) — Pesquisa &amp; Inovação</div>
        <p>Direção técnica de P&amp;D e inovação na conversão de resíduos têxteis em carbonos precursores e grafeno, com escalonamento de planta piloto para escala industrial em parceria com o <span class="partner">SENAI ISI Eletroquímica</span>.</p>
      </article>
      <article class="role">
        <h3>Projeto Retransformar</h3>
        <div class="subtitle">Pesquisador Colaborador — UFF/LEI</div>
        <p>Pesquisa na UFF (Universidade Federal Fluminense), por meio do LEI (Laboratório de Empreendimentos Inovadores), em pirólise de lodo de ETE para biochar agregado de nutrientes, em Niterói (RJ).</p>
      </article>
    </div>
  </section>
  <section class="section">
    <h2 class="section-title">Formação Acadêmica</h2>
    <div class="education-grid">{education_html}</div>
  </section>
  <section class="section">
    <h2 class="section-title">Competências Estratégicas</h2>
    <div class="competency-grid">{competencies_html}</div>
  </section>
</div>
<footer class="footer"><div class="footer-grid">
  <div>
    <h2>Vamos construir o próximo projeto?</h2>
    <p class="reply">Respondo rapidamente seu contato.</p>
    <div class="socials">{social_html}</div>
  </div>
  <div class="contacts">
    <a class="contact" href="https://www.ninnomuniz.com">{ICONS['globe']}<span>www.ninnomuniz.com</span></a>
    <a class="contact" href="mailto:rafael@ninnomuniz.com">{ICONS['mail']}<span>rafael@ninnomuniz.com</span></a>
    <a class="contact" href="{wa}">{ICONS['whatsapp']}<span>+55 (43) 99692-6350 · WhatsApp</span></a>
  </div>
  <a class="qr" href="https://www.ninnomuniz.com" aria-label="Acessar o site"><img src="{qr}" alt="QR Code para www.ninnomuniz.com">Acesse o site</a>
</div></footer>
</main></body></html>'''

(WORK / 'curriculo.html').write_text(html, encoding='utf-8')


async def render() -> None:
    raw_pdf = WORK / 'curriculo-sem-metadados.pdf'
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        page = await browser.new_page()
        await page.set_content(html, wait_until='load')
        await page.evaluate('document.fonts.ready')
        dimensions = await page.evaluate('({width: document.documentElement.scrollWidth, height: document.documentElement.scrollHeight})')
        print('Dimensões renderizadas:', dimensions)
        overflow = await page.evaluate('''() => [...document.querySelectorAll('.page, .content, .metric, .role, .education, .competency, .footer')].filter(el => el.scrollHeight > el.clientHeight + 2 || el.scrollWidth > el.clientWidth + 2).map(el => ({class:el.className, height:el.clientHeight, scroll:el.scrollHeight, width:el.clientWidth, scrollWidth:el.scrollWidth}))''')
        print('Blocos com transbordamento:', overflow)
        if overflow:
            raise RuntimeError('Há conteúdo fora dos limites da página: ' + str(overflow))
        await page.pdf(path=str(raw_pdf), format='A4', print_background=True, prefer_css_page_size=True)
        await browser.close()

    reader = PdfReader(str(raw_pdf))
    if len(reader.pages) != 1:
        raise RuntimeError(f'O material deveria ter 1 página, mas gerou {len(reader.pages)}.')
    writer = PdfWriter()
    writer.add_page(reader.pages[0])
    writer.add_metadata({
        '/Title': 'Currículo Executivo — Rafael Ninno Muniz',
        '/Author': 'Rafael Ninno Muniz',
        '/Subject': 'Síntese executiva: liderança, formação acadêmica e competências estratégicas',
        '/Keywords': 'Rafael Ninno Muniz, TexGenera, grafeno, pirólise, P&D, engenharia',
    })
    with OUT.open('wb') as output:
        writer.write(output)

    result = PdfReader(str(OUT))
    text = result.pages[0].extract_text()
    required = [
        '70+', '100+', '14.5k+', '4 + 2', 'Diretor Técnico (CTO)',
        'SENAI ISI Eletroquímica', 'Projeto Retransformar',
        'Pesquisador Colaborador', 'Universidade Federal Fluminense',
        'www.ninnomuniz.com', 'rafael@ninnomuniz.com',
    ]
    missing = [item for item in required if item not in text]
    forbidden = [item for item in ['LightFy', 'E-Fuzzy', 'biodigestão', 'Coordenador Técnico'] if item.lower() in text.lower()]
    links = []
    for annotation in result.pages[0].get('/Annots', []):
        obj = annotation.get_object()
        action = obj.get('/A')
        if action and action.get('/URI'):
            links.append(action.get('/URI'))
    print('Páginas:', len(result.pages))
    print('Textos obrigatórios ausentes:', missing)
    print('Termos excluídos encontrados:', forbidden)
    print('Links ativos:', len(links))
    for link in links:
        print('-', link)
    if missing or forbidden or len(links) < 8:
        raise RuntimeError('A validação de conteúdo ou links falhou.')
    print('PDF salvo em:', OUT)


asyncio.run(render())
