import json
import time
import os
import openpyxl
from bairro import fetch_bairro
from selecione import fetch_selecione
from playwright.sync_api import sync_playwright
from Estado_de_atendimento import fetch_estado_de
from município_de_atendimento import fetch_municipio_de
from qual_tipo_de_estabelecimento import fetch_qual_tipo_de


PROGRESS_FILE = "progress.json"


def load_progress():
    if os.path.exists(PROGRESS_FILE):
        with open(PROGRESS_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    else:
        return {"plan_index": 0, "estado_index": 0, "municipio_index": 0, "tipo_index": 0, "bairro_index": 0}

def save_progress(progress):
    with open(PROGRESS_FILE, "w", encoding="utf-8") as f:
        json.dump(progress, f, indent=4, ensure_ascii=False)

def capture_requests_and_responses(page):

    def handle_request(request):
        # if "https://www.bradescoseguros.com.br/PA_BSSI-buscareferv2/rest/localidade/uf" in request.url:
        #     estado_headers = dict(request.headers)
        #     fetch_estado_de(estado_headers)
        
        # if "https://www.bradescoseguros.com.br/PA_BSSI-buscareferv2/rest/localidade/cidade" in request.url:
        #     municipio_headers = dict(request.headers)
        #     fetch_municipio_de(municipio_headers)
        
        # if "https://www.bradescoseguros.com.br/PA_BSSI-buscareferv2/rest/estabelecimento/listar" in request.url:
        #     qual_tipo_headers = dict(request.headers)
        #     fetch_qual_tipo_de(qual_tipo_headers)
        
        if "https://www.bradescoseguros.com.br/PA_BSSI-buscareferv2/rest/referenciado/bairro" in request.url:
            bairro_headers = dict(request.headers)
            fetch_bairro(bairro_headers)

        if "https://www.bradescoseguros.com.br/PA_BSSI-buscareferv2/rest/referenciado/listar" in request.url:
            with open("selecione_headers.json", 'w', encoding='utf-8') as j:
                json.dump(dict(request.headers), j, indent=4)

    page.on("request", handle_request)

def apply_filter_in_browser():
    proxy_host = "proxy.soax.com"
    proxy_port = 10435
    url = "https://www.bradescoseguros.com.br/clientes/produtos/plano-saude/consulta-de-rede-referenciada"

    progress = load_progress()

    while True:
        dropdown_button_count = 0
        browser = None
        try:
            with sync_playwright() as p:
                browser = p.chromium.launch(
                    headless=False,
                    proxy={"server": f"http://{proxy_host}:{proxy_port}"}
                )
                page = browser.new_page()
                capture_requests_and_responses(page)
                page.set_default_timeout(120000)

                page.goto(url, timeout=180000)
                print(f"proxy_port : {proxy_port}")

                # cookie popup
                try:
                    page.wait_for_selector("//button[@class='adopt-c-ciriwF']", timeout=5000)
                    page.click("//button[@class='adopt-c-ciriwF']")
                except:
                    pass

                # iniciar busca
                page.wait_for_selector("//a[@id='btn-iniciar-busca']", timeout=5000)
                page.click("//a[@id='btn-iniciar-busca']")

                # planos wali li
                page.wait_for_selector("//li[@data='planos']", timeout=5000)
                page.click("//li[@data='planos']")

                # load excel data
                plans = [p[0] for p in openpyxl.load_workbook("selecione_seu_plano.xlsx").active.iter_rows(min_row=2, max_col=1, values_only=True) if p[0]]
                estados = [e[0] for e in openpyxl.load_workbook("estado_de_atendimento.xlsx").active.iter_rows(min_row=2, max_col=1, values_only=True) if e[0]]
                municipios = [m[0] for m in openpyxl.load_workbook("município_de_atendimento.xlsx").active.iter_rows(min_row=2, max_col=1, values_only=True) if m[0]]
                tipos = [t[0] for t in openpyxl.load_workbook("qual_tipo_de_estabelecimento.xlsx").active.iter_rows(min_row=2, max_col=1, values_only=True) if t[0]]

                # loops with resume system
                for p_idx in range(progress["plan_index"], len(plans)):
                    if dropdown_button_count != 0:
                        page.wait_for_selector("//li[@class='option js-option-trigger']")
                        t_idx_button = page.locator("//li[@class='option js-option-trigger']")
                        t_idx_button.nth(0).click()
                    plan_val = plans[p_idx]
                    print(plan_val)
                    page.select_option("#busca-selecione-rede", label=plan_val)
                    progress["plan_index"] = p_idx
                    save_progress(progress)


                    for e_idx in range(progress["estado_index"], len(estados)):
                        if dropdown_button_count != 0:
                            page.wait_for_selector("//li[@class='option js-option-trigger']")
                            t_idx_button = page.locator("//li[@class='option js-option-trigger']")
                            t_idx_button.nth(1).click()
                        estado_val = estados[e_idx]
                        print(estado_val)
                        page.select_option("#busca-refer-estado", label=estado_val)
                        progress["estado_index"] = e_idx
                        save_progress(progress)


                        for m_idx in range(progress["municipio_index"], len(municipios)):
                            mun_val = municipios[m_idx]
                            print(mun_val)
                            page.select_option("#busca-refer-municipio", label=mun_val)
                            progress["municipio_index"] = m_idx
                            save_progress(progress)


                            for t_idx in range(progress["tipo_index"], len(tipos)):
                                if dropdown_button_count != 0:
                                    try:
                                        page.wait_for_selector("//li[@class='option js-option-trigger']")
                                        t_idx_button = page.locator("//li[@class='option js-option-trigger']")
                                        t_idx_button.nth(2).click()
                                        print("button click")
                                    except:
                                        print("button not click")
                                tipo_val = tipos[t_idx]
                                print(tipo_val)
                                page.select_option("#busca-refer-estabelecimento1", label=tipo_val)
                                progress["tipo_index"] = t_idx
                                save_progress(progress)

                                # Especialidade
                                page.wait_for_selector("#busca-refer-especialidade1", timeout=5000)
                                page.select_option("#busca-refer-especialidade1", label="Todas as Especialidades")
                                page.wait_for_timeout(3000)
                                # again button click
                                page.wait_for_selector("//li[@class='option js-option-trigger']")
                                t_idx_button = page.locator("//li[@class='option js-option-trigger']")
                                t_idx_button.nth(2).click()
                                page.wait_for_selector("//li[@class='option js-option-trigger']")
                                t_idx_button = page.locator("//li[@class='option js-option-trigger']")
                                t_idx_button.nth(2).click()
                                bairros = [b[0] for b in openpyxl.load_workbook("bairro.xlsx").active.iter_rows(min_row=2, max_col=1, values_only=True) if b[0]]
                                try:
                                    for b_idx in range(progress["bairro_index"], len(bairros)):
                                        if dropdown_button_count != 0:
                                            page.wait_for_selector("//li[@class='option js-option-trigger']")
                                            t_idx_button = page.locator("//li[@class='option js-option-trigger']")
                                            t_idx_button.nth(3).click()
                                        bairro_val = bairros[b_idx]
                                        print(bairro_val)
                                        page.wait_for_selector("span.title", timeout=5000)
                                        page.locator("span.title", has_text=bairro_val).click()

                                        progress["bairro_index"] = b_idx
                                        save_progress(progress)

                                        # Buscar button
                                        button = page.locator("#buscar-button")
                                        button.wait_for(state="visible", timeout=10000)
                                        button.click(force=True)

                                        dropdown_button_count += 1

                                        # save cookies
                                        cookies = page.context.cookies()
                                        cookies_dict = {cookie["name"]: cookie["value"] for cookie in cookies}
                                        with open("cookies.json", "w", encoding="utf-8") as f:
                                            json.dump(cookies_dict, f, indent=4, ensure_ascii=False)

                                        # save data
                                        product_json = fetch_selecione()
                                        with open(f"{tipo_val}.json", 'w', encoding='utf-8') as jj:
                                            json.dump(product_json, jj, indent=4)
                                        break
                                except:
                                    try:
                                        page.wait_for_selector("//button[@class='bs-modal__close-btn ht-exception']")
                                        crose_button = page.query_selector("//button[@class='bs-modal__close-btn ht-exception']")
                                        crose_button.click(force=True)
                                    except:
                                        pass

                                # reset bairro after full run
                                progress["bairro_index"] = 0
                                save_progress(progress)

                            progress["tipo_index"] = 0
                            save_progress(progress)

                        progress["municipio_index"] = 0
                        save_progress(progress)

                    progress["estado_index"] = 0
                    save_progress(progress)

                progress["plan_index"] = 0
                save_progress(progress)

        except Exception as e:
            print(f"Error: {e}")
            proxy_port += 1
            continue

        finally:
            if browser:
                try:
                    browser.close()
                except:
                    pass

if __name__ == "__main__":
    product_data = []
    apply_filter_in_browser()

