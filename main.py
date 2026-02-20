import os
import re
from fastapi import FastAPI, HTTPException
from playwright.sync_api import sync_playwright

app = FastAPI()

# Caminho da sessão (Onde os cookies estarão no Coolify)
# Certifique-se de mapear este caminho no Storage do Coolify
USER_DATA_DIR = "/app/adobe_session"

def disparar_automacao():
    with sync_playwright() as p:
        # Verifica se a pasta de sessão existe
        if not os.path.exists(USER_DATA_DIR):
            return {"status": "erro", "mensagem": "Pasta de sessão não encontrada no servidor."}

        browser = p.chromium.launch_persistent_context(
            USER_DATA_DIR,
            headless=True,
            args=["--no-sandbox", "--disable-dev-shm-usage"]
        )
        
        page = browser.new_page()
        
        try:
            # URL que você obteve no codegen
            url = "https://adminconsole.adobe.com/F5054E24628695320A495C08@AdobeOrg/account/billing-history"
            
            print(f"Acessando: {url}")
            page.goto(url, wait_until="networkidle", timeout=60000)

            # 1. Selecionar a fatura mais recente (Dinâmico)
            # Procura por "Selecionar" seguido de qualquer número
            fatura_check = page.get_by_role("checkbox", name=re.compile(r"Selecionar \d+")).first
            fatura_check.wait_for(state="visible", timeout=15000)
            fatura_check.check()

            # 2. Fluxo de Email (Seu código do codegen)
            page.get_by_test_id("open-email-modal-button").click()
            
            input_email = page.get_by_role("textbox", name="Adicionar emails (máximo de")
            input_email.fill("victtor.monteiro@bambui.com.br")
            input_email.press("Enter")
            
            # 3. Clicar no botão final de enviar
            page.get_by_test_id("cta-button").click()
            
            # Aguarda confirmação visual ou tempo de segurança
            page.wait_for_timeout(5000)
            
            browser.close()
            return {"status": "sucesso", "mensagem": "Fatura enviada com sucesso pela Adobe"}

        except Exception as e:
            # Tira print do erro para ajudar no debug se falhar
            page.screenshot(path="debug_erro.png")
            browser.close()
            raise HTTPException(status_code=500, detail=str(e))

@app.get("/trigger-adobe")
async def trigger_adobe():
    resultado = disparar_automacao()
    return resultado

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)