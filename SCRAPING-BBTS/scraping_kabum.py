import asyncio
import logging
from dataclasses import dataclass
from typing import Optional, List
from playwright.async_api import async_playwright, TimeoutError as PWTimeout
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.pagesizes import A4

# logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%H:%M:%S"
)
logger = logging.getLogger(__name__)

DEFAULT_MAX_SCROLLS = 60  

@dataclass
class Item:
    site: str
    query: str
    titulo: str
    preco_txt: str
    preco_num: Optional[float]
    url: str
    descricao: Optional[str] = None

async def fechar_cookies(pagina):
    try:
        # vários seletores possíveis para cookie
        for sel in [
            "button:has-text('Aceitar')",
            "button:has-text('Aceitar todos')",
            "[data-testid='cookie-accept']",
            "button[aria-label*='aceitar' i]"
        ]:
            try:
                btn = pagina.locator(sel).first
                if await btn.count() > 0 and await btn.is_visible():
                    await btn.click(timeout=2000)
                    logger.debug("Banner de cookies fechado.")
                    return
            except Exception:
                continue
    except Exception:
        pass

def extrair_preco_num(preco_txt: str) -> Optional[float]:
    try:
        preco_txt = preco_txt.replace("R$", "").replace(".", "").replace(",", ".").strip()
        return float(preco_txt)
    except Exception:
        return None

async def extrair_detalhes_produto(ctx, item: Item) -> str:
    pagina = await ctx.new_page()
    try:
        await pagina.goto(item.url, wait_until="domcontentloaded", timeout=40000)
        await fechar_cookies(pagina)
        await pagina.wait_for_load_state("networkidle")

        # Rolagem leve
        for _ in range(3):
            await pagina.mouse.wheel(0, 1000)
            await asyncio.sleep(0.5)

        try:
            await pagina.wait_for_selector("#description", timeout=15000)
            descricao = await pagina.locator("#description").inner_text()
            descricao = descricao.strip()
            if len(descricao) > 30:
                return descricao
        except Exception:
            pass

        try:
            el = pagina.locator("div[data-ficha='descricao']")
            if await el.count() > 0:
                texto = await el.first.inner_text()
                if len(texto.strip()) > 30:
                    return texto.strip()
        except:
            pass

        # meta description (fallback final)
        try:
            meta = await pagina.locator("meta[name='description']").get_attribute("content")
            if meta and len(meta.strip()) > 20:
                return meta.strip()
        except:
            pass

    except Exception as e:
        logger.error(f"Erro ao extrair descrição ({item.url}): {e}")

    finally:
        await pagina.close()

    return ""


# rolagem robusta: scrollIntoView no último anchor + fallback window.scrollBy
async def rolar_ate_parar(pagina, anchor_selector: str, max_scrolls=DEFAULT_MAX_SCROLLS, pausa=1.2, salvar_debug=False) -> int:
    """
    Rolagem que realmente aciona IntersectionObserver:
    - espera e usa scrollIntoView() no último elemento encontrado;
    - se não houver elementos ainda, faz window.scrollBy;
    - repete até não ver crescimento por 3 iterações ou atingir max_scrolls.
    """
    logger.info("Iniciando rolagem inteligente (scrollIntoView / window.scrollBy)...")
    ultimo = -1
    incremento_estavel = 0

    for i in range(max_scrolls):
        # 1) tenta scrollIntoView no último elemento (se existir)
        try:
            res = await pagina.evaluate(
                """(sel) => {
                    const els = Array.from(document.querySelectorAll(sel));
                    if (els.length === 0) {
                        window.scrollBy(0, window.innerHeight * 0.9);
                        return {method: 'window.scrollBy', found: 0};
                    }
                    const last = els[els.length - 1];
                    last.scrollIntoView({block: 'end', behavior: 'auto'});
                    return {method: 'scrollIntoView', found: els.length};
                }""",
                anchor_selector
            )
            logger.debug(f"Scroll method: {res.get('method')}, found: {res.get('found')}")
        except Exception as e:
            logger.debug(f"evaluate scrollIntoView falhou: {e}")
            try:
                await pagina.evaluate("window.scrollBy(0, window.innerHeight * 0.9)")
            except Exception:
                pass

        # 2) espera para o front-end hidratar (aumente se a conexão for lenta)
        await asyncio.sleep(pausa)

        # opcional: salvar screenshot para debug
        if salvar_debug:
            try:
                await pagina.screenshot(path=f"debug_scroll_iter_{i+1}.png", full_page=False)
                logger.debug(f"Screenshot debug_scroll_iter_{i+1}.png salvo.")
            except Exception as e:
                logger.debug(f"Falha ao salvar screenshot: {e}")

        # 3) conta anchors diretamente via DOM
        try:
            anchors = await pagina.query_selector_all(anchor_selector)
            atual = len(anchors)
        except Exception as e:
            logger.warning(f"Erro ao contar anchors: {e}")
            atual = -1

        logger.info(f"[Scroll {i+1}] Anchors encontrados: {atual}")

        # 4) lógica de parada
        if atual <= ultimo:
            incremento_estavel += 1
        else:
            incremento_estavel = 0

        if incremento_estavel >= 3:
            logger.info("Rolagem encerrada — sem novos elementos após múltiplas tentativas.")
            break

        ultimo = atual

    logger.info(f"Rolagem finalizada. Total de anchors: {ultimo}")
    return ultimo

async def run_task(query: str = "mousepad", site: str = "kabum"):
    async with async_playwright() as p:
        navegador = await p.chromium.launch(headless=True)
        ctx = await navegador.new_context(locale="pt-BR")
        pagina = await ctx.new_page()

        base_url = "https://www.kabum.com.br"
        logger.info(f"Abrindo site: {base_url}")
        await pagina.goto(base_url, wait_until="domcontentloaded", timeout=20000)
        await fechar_cookies(pagina)

        # espera campo de busca
        try:
            await pagina.wait_for_selector("[data-testid='searchbar-search-input']", timeout=15000)
        except PWTimeout:
            logger.warning("Campo de busca não apareceu; abortando.")
            await navegador.close()
            return

        # digita e envia busca (usar data-testid)
        campo_busca = pagina.get_by_test_id("searchbar-search-input")
        await campo_busca.fill(query)
        # tenta clicar no botão (se existir) e press Enter como fallback
        try:
            btn = pagina.get_by_test_id("buttonBuscaKabum")
            if await btn.count() > 0:
                await btn.click()
            else:
                await campo_busca.press("Enter")
        except Exception:
            await campo_busca.press("Enter")

        logger.info(f"Pesquisa enviada: {query}")

        # AGUARDA explicitamente anchors (usando selector de anchor preciso)
        anchor_selector = "a.productLink[href*='/produto/'], a[href*='/produto/']"
        try:
            # espera que pelo menos 1 anchor esteja attached ao DOM (mais confiável que networkidle)
            await pagina.wait_for_selector(anchor_selector, state="attached", timeout=20000)
            # dá um tempinho para React hidratar outros itens
            await asyncio.sleep(1.0)
        except PWTimeout:
            logger.warning("Nenhum anchor encontrado após pesquisa (timeout). Continuando mesmo assim.")

        # faz rolagem inteligente para carregar / hidratar os produtos
        await rolar_ate_parar(pagina, anchor_selector=anchor_selector, max_scrolls=DEFAULT_MAX_SCROLLS, pausa=1.2, salvar_debug=False)

        # coleta anchors diretamente do DOM (query_selector_all)
        anchors = await pagina.query_selector_all(anchor_selector)
        logger.info(f"Total de anchors coletados: {len(anchors)}")

        items: List[Item] = []
        for a in anchors:
            try:
                href = await a.get_attribute("href") or ""
                if not href:
                    continue
                # normaliza URL absoluta
                if href.startswith("/"):
                    href = base_url.rstrip("/") + href
                # titulo e preço: tenta seletores internos do anchor
                titulo = ""
                try:
                    t_el = await a.query_selector("span[data-testid='product-card-name'], span.nameCard, h2, h3")
                    if t_el:
                        titulo = (await t_el.inner_text()).strip()
                except Exception:
                    pass
                if not titulo:
                    try:
                        titulo = (await a.inner_text()).strip()
                    except Exception:
                        titulo = ""

                preco_txt = ""
                try:
                    p_el = await a.query_selector("span[data-testid='product-card-price'], span.priceCard, span[class*='price']")
                    if p_el:
                        preco_txt = (await p_el.inner_text()).strip()
                except Exception:
                    preco_txt = ""

                preco_num = extrair_preco_num(preco_txt)

                items.append(Item(site=site, query=query, titulo=titulo, preco_txt=preco_txt, preco_num=preco_num, url=href))
            except Exception as e:
                logger.warning(f"Erro ao processar anchor: {e}")
                continue

        logger.info(f"Items extraídos: {len(items)}")
        await ctx.close()

        # extrai descrições em paralelo (limite de concorrência)
        sem = asyncio.Semaphore(5)
        async def proc(it: Item):
            async with sem:
                ctx_local = await navegador.new_context(base_url=base_url, locale="pt-BR")
                try:
                    it.descricao = await extrair_detalhes_produto(ctx_local, it)
                finally:
                    await ctx_local.close()
        
        await asyncio.gather(*(proc(it) for it in items))
        return items


def salvar_pdf(items: List[Item], nome_arquivo = "dados_extraidos.pdf"):
    """
    Gera um PDF dos dados extraídos
    """
    doc = SimpleDocTemplate(nome_arquivo, pagesize=A4)
    styles = getSampleStyleSheet()
    story = []
    
    titulo_style = styles["Title"]
    header_style = styles["Heading2"]
    normal_style = styles["BodyText"]
    
    story.append(Paragraph("Relatório de Produtos Extraídos", titulo_style))
    story.append(Spacer(1, 20))
    
    for item in items:
        story.append(Paragraph(f"<b>Produto:</b> {item.titulo}", header_style))
        story.append(Paragraph(f"<b>Preço:</b> {item.preco_txt}", normal_style))
        story.append(Paragraph(f"<b>URL:</b> {item.url}", normal_style))
        
        if item.descricao:
            story.append(Paragraph("<b>Descrição:</b>", normal_style))
            story.append(Paragraph(item.descricao.replace("\n","<br/>"), normal_style))
        else:
            story.append(Paragraph("<b>Descrição:</b> não encontrada.", normal_style))

        story.append(Spacer(1, 20))
        
    doc.build(story)
    logger.debug(f"PDF gerado: {nome_arquivo}") 
    
    
def executar_scraping(query: str, output_filename: str = None) -> str:
    """
    Executa o scraping e retorna o caminho do PDF gerado.
    
    Args:
        query: Termo de busca
        output_filename: Nome do arquivo de saída (opcional)
    
    Returns:
        Caminho completo do arquivo PDF gerado
    """
    if not output_filename:
        # Gera nome único com timestamp
        import time
        timestamp = int(time.time())
        output_filename = f"relatorio_{query.replace(' ', '_')}_{timestamp}.pdf"
    
    itens = asyncio.run(run_task(query))
    salvar_pdf(itens, output_filename)
    
    return output_filename

if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1:
        query = sys.argv[1]
        output = sys.argv[2] if len(sys.argv) > 2 else None
        result = executar_scraping(query, output)
        print(f"PDF_GERADO:{result}")
    else:
        itens = asyncio.run(run_task("mouse"))
        salvar_pdf(itens, "relatorio_mouses_kabum.pdf")