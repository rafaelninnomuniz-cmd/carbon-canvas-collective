import base64, io, asyncio, qrcode, urllib.parse
import numpy as np
from PIL import Image
# --- header art: graphene fused into solid bg, no seams ---
W,H=1240,366; BG=(11,18,20)
src=Image.open('/dev-server/src/assets/social-cover.jpg').convert('RGB').crop((780,0,1200,275)).resize((620,366),Image.LANCZOS)
canvas=Image.new('RGB',(W,H),BG); x0=W-620
a=np.zeros((366,620))
xs=np.linspace(0,1,620); ys=np.linspace(0,1,366)
ss=lambda t:t*t*(3-2*t)
hx=ss(np.clip(xs/0.75,0,1)); vy=ss(np.clip((1-ys)/0.6,0,1))
a=np.outer(vy,hx)*0.92
arr=np.array(canvas).astype(float); s=np.array(src).astype(float)
arr[:,x0:]=arr[:,x0:]*(1-a[...,None])+s*a[...,None]
buf=io.BytesIO(); Image.fromarray(arr.astype('uint8')).save(buf,'JPEG',quality=92)
HERO=base64.b64encode(buf.getvalue()).decode()
q=qrcode.QRCode(border=1,box_size=10); q.add_data('https://www.ninnomuniz.com'); q.make()
b=io.BytesIO(); q.make_image(fill_color='black',back_color='white').save(b); QR=base64.b64encode(b.getvalue()).decode()
WA='https://wa.me/5543996926350?text='+urllib.parse.quote('Olá Rafael, vim através do website! Gostaria de maiores informações sobre seus serviços.')
svc=[('Consultoria Estratégica','Diagnóstico tecnológico, roadmap de inovação e suporte a decisões em projetos de materiais avançados.'),
('Desenvolvimento de Processos','Concepção e otimização de rotas para conversão de resíduos em carbonos avançados e grafeno.'),
('Projetos de Inovação','Estruturação e execução de projetos de P&D com instituições de pesquisa e indústria.'),
('Educação & Treinamento','Formação de equipes, cursos e mentorias em ciência de materiais, sustentabilidade e inovação.')]
G,C,P='#34d399','#22d3ee','#a78bfa'
steps=[(1,'Caracterização da Biomassa','Análise físico-química da matéria-prima para definir a configuração ideal do reator e prever rendimentos.'),
(1,'Testes em Escala Piloto','Validação prática dos rendimentos e identificação antecipada de gargalos operacionais antes da escala industrial.'),
(1,'Laudos Laboratoriais','Certificação técnica e comercial dos produtos (biochar, bio-óleo, syngas) para garantir aceitação no mercado.'),
(1,'Parecer Técnico','Interpretação especializada dos laudos para alinhar a produção às demandas reais dos compradores.'),
(2,'EVTE — Estudo de Viabilidade','O coração do projeto: análise de CAPEX, OPEX e sensibilidade financeira para confirmar se o negócio é rentável.'),
(2,'Plano de Negócios','Estratégias detalhadas de mercado, operações e marketing baseadas no melhor cenário apontado pelo EVTE.'),
(3,'Projeto Básico de Engenharia','Arquitetura preliminar, fluxogramas de processo e balanços de massa da planta industrial.'),
(3,'Projeto Executivo','Detalhamento final de manuais, automação e componentes para construção e comissionamento da unidade.')]
ph={1:('NEGÓCIO',G),2:('ESTRATÉGIA',C),3:('TECNOLOGIA',P)}
fails=[('Falha logística','Plantas distantes da fonte de matéria-prima são fatais. O frete engole a margem e inviabiliza o OPEX antes do primeiro mês.'),
('Negócio sem EVTE','Comprar reator antes de validar mercado e viabilidade econômica. Tecnologia não cria viabilidade — apenas executa um modelo que já faz sentido.'),
('Erros de engenharia básica','Falta de controle de O<sub>2</sub>, isolamento térmico deficiente, condensação ineficiente e instalações sem proteção contra explosão geram passivos diários.')]
sv=''.join(f'<div class="card"><h4>{t}</h4><p>{d}</p></div>' for t,d in svc)
st=''.join(f'<div class="step" style="border-left-color:{ph[f][1]}"><div class="n" style="color:{ph[f][1]}">{i+1:02d}</div><div><div class="ph" style="color:{ph[f][1]}">FASE {f} — {ph[f][0]}</div><h4>{t}</h4><p>{d}</p></div></div>' for i,(f,t,d) in enumerate(steps))
fl=''.join(f'<div class="fail"><h4>⚠ {t}</h4><p>{d}</p></div>' for t,d in fails)
html=f'''<html><head><meta charset="utf-8"><style>
@page{{size:A4;margin:0}}*{{box-sizing:border-box;margin:0}}
body{{width:210mm;height:297mm;background:#0b1214;color:#e6eef0;font-family:"Noto Sans",sans-serif;overflow:hidden}}
.hero{{height:64mm;padding:8mm 12mm 0;background:url(data:image/jpeg;base64,{HERO}) center/100% 100% no-repeat}}
.tag,.sec{{font-size:8pt;letter-spacing:.25em;font-weight:700;color:{G};text-transform:uppercase}}
h1{{font-size:26pt;line-height:1.08;margin:4mm 0 2.5mm;font-weight:700}}
.gr{{background:linear-gradient(90deg,{G},{C});-webkit-background-clip:text;background-clip:text;color:transparent;display:inline-block;padding-bottom:1mm}}
.lead{{font-size:10pt;color:#b7c4c8;max-width:120mm;line-height:1.4}}.who{{font-size:9pt;margin-top:3mm}}.who b{{color:{G}}}
.wrap{{padding:0 12mm}}.sec{{margin:3mm 0 2mm}}
.cards{{display:grid;grid-template-columns:repeat(4,1fr);gap:2.5mm}}
.card,.step{{background:#111b1e;border:1px solid #1f2d31;border-radius:3mm;padding:2.3mm 3mm}}
h4{{font-size:9pt;font-weight:700;margin-bottom:1mm}}p{{font-size:7.2pt;color:#9fb0b5;line-height:1.35}}
.steps{{display:grid;grid-template-columns:1fr 1fr;gap:2mm}}
.step{{display:flex;gap:3mm;border-left:3px solid}}.n{{font-size:17pt;font-weight:700}}.ph{{font-size:6.5pt;letter-spacing:.15em}}
.quote{{margin-top:3mm;background:#0f2a24;border:1px solid #1d4a3e;border-radius:3mm;padding:2.5mm 5mm;font-style:italic;font-size:8.8pt}}
.quote span{{display:block;font-style:normal;color:{G};font-size:7.5pt;margin-top:1mm}}
.fails{{display:grid;grid-template-columns:repeat(3,1fr);gap:2.5mm}}.fail{{background:#1a1416;border:1px solid #4a2326;border-radius:3mm;padding:3mm}}.fail h4{{color:#f87171}}
.sec.r{{color:#f87171}}
.foot{{display:flex;align-items:center;gap:5mm;border-top:1px solid #1f2d31;margin-top:3mm;padding-top:3mm}}
.foot .t{{flex:1}}.foot h3{{font-size:12pt}}.foot small{{color:#9fb0b5;font-size:8.5pt}}
.btns{{display:flex;flex-direction:column;gap:2mm;width:50mm}}
.btns a{{text-align:center;text-decoration:none;font-size:8.5pt;font-weight:700;padding:2mm;border-radius:5mm;border:1.5px solid {G};color:{G}}}
.btns a.w{{background:{G};color:#0b1214}}.btns a.s{{border-color:{C};color:{C}}}
.qr{{text-decoration:none;text-align:center;font-size:6.5pt;color:#9fb0b5}}.qr img{{width:20mm;display:block;border-radius:1.5mm;margin-bottom:1mm}}
</style></head><body>
<div class="hero"><div class="tag">Serviços &amp; Metodologia</div>
<h1>Primeiro o negócio,<br><span class="gr">por último a tecnologia.</span></h1>
<div class="lead">Pirólise, gaseificação e biodigestão: transformo resíduos em energia, carbonos avançados e grafeno — com projetos validados antes do primeiro investimento em equipamento.</div>
<div class="who"><b>Rafael Ninno Muniz, PhD</b> — Engenheiro · Consultor · Pesquisador · Educador</div></div>
<div class="wrap"><div class="sec">Serviços</div><div class="cards">{sv}</div>
<div class="sec">Metodologia dos 8 passos — do negócio à engenharia</div><div class="steps">{st}</div>
<div class="quote">“Tecnologia é meio, estratégia é direção. Quando essa ordem se inverte, o destino é sempre o mesmo: desperdício, frustração e uma lição cara sobre decisões mal fundamentadas.”<span>— Rafael Ninno Muniz, PhD</span></div>
<div class="sec r">Por que projetos fracassam</div><div class="fails">{fl}</div>
<div class="foot"><div class="t"><h3>Vai investir em uma planta? Fale comigo antes de comprar o reator.</h3><small>Respondo rapidamente seu contato.</small></div>
<div class="btns"><a class="w" href="{WA}">WhatsApp +55 (43) 99692-6350</a><a href="mailto:rafael@ninnomuniz.com">rafael@ninnomuniz.com</a><a class="s" href="https://www.ninnomuniz.com">www.ninnomuniz.com</a></div>
<a class="qr" href="https://www.ninnomuniz.com"><img src="data:image/png;base64,{QR}">Acesse o site</a></div></div>
</body></html>'''
from playwright.async_api import async_playwright
async def m():
  async with async_playwright() as p:
    br=await p.chromium.launch(); pg=await br.new_page(); await pg.set_content(html)
    await pg.pdf(path='servicos-metodologia-8-passos-PT.pdf',format='A4',print_background=True,page_ranges='1'); await br.close()
asyncio.run(m())
