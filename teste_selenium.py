import pandas as pd
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.keys import Keys
import time
import traceback
import datetime
from dotenv import load_dotenv
import os

load_dotenv()

LOGIN_URL = 'https://erp.unimedjp.com.br/totvs-menu/#/totvs-menu/program-html/hat.beneficiariesExchangeQuery/'
USUARIO = os.getenv('USUARIO')
SENHA = os.getenv('SENHA')

LINHA_INICIAL = 0
CAMINHO_EXCEL = r'C:\Users\andre.cmartins\Documents\Teste_aut\rev_08_20.xlsx'
CAMINHO_LOG = r'c:\Users\andre.cmartins\Documents\Teste_aut\erros_20.log'
CAMINHO_REC= r'C:\Users\andre.cmartins\Documents\Teste_aut\linhas_at.log'
CAMINHO_ER= r'C:\Users\andre.cmartins\Documents\Teste_aut\refazer.log'

df = pd.read_excel(CAMINHO_EXCEL)

print("Abrindo navegador...")
chrome_options = Options()
# chrome_options.add_argument('--headless')
# chrome_options.add_argument('--disable-gpu')
# chrome_options.add_argument('--window-size=1920,1080')
# chrome_options.add_argument('--no-sandbox')
# chrome_options.add_argument('--disable-dev-shm-usage')

driver = webdriver.Chrome(options=chrome_options)
wait = WebDriverWait(driver, 10)

        
print("Acessando URL...")
driver.get(LOGIN_URL)

print("Fazendo login...")
usuario_input = wait.until(EC.visibility_of_element_located((By.CSS_SELECTOR, 'input#txtUsername')))
usuario_input.send_keys(USUARIO)
senha_input = driver.find_element(By.ID, "txtPassword")
senha_input.send_keys(SENHA)
driver.find_element(By.ID, "btnEntrar").click()

print("Aguardando pagina(iframe) carregar...")
wait.until(EC.frame_to_be_available_and_switch_to_it('extView2'))

for index, row in df.iloc[LINHA_INICIAL:].iterrows():
    unidade = str(row["CD_UNIDADE"])
    carteira = str(row["CD_CARTEIRA_USUARIO"])
    print(f"\n=== Iniciando linha {index + 1} === Unidade: {unidade} | Carteira: {carteira}")
    try:
        texto_erro = 'Nenhum pop-up visível para capturar.'
        
        try:
            print("Localizando campo Unidade...")
            campo_unidade2 = wait.until(EC.presence_of_element_located((
            By.XPATH, "/html/body/app-root/app-beneficiaries-exchange-query-list/po-page-default/po-page/div/po-page-content/div/form/po-list-view/div/div/div/div/div[2]/div[1]/po-lookup[1]/po-field-container/div/div[2]/input"
            )))
            print("Localizando campo Carteira...")
            campo_carteira2 = wait.until(EC.presence_of_element_located((
            By.XPATH, "/html/body/app-root/app-beneficiaries-exchange-query-list/po-page-default/po-page/div/po-page-content/div/form/po-list-view/div/div/div/div/div[2]/div[1]/po-input/po-field-container/div/div[2]/input"
            )))

            print("Preenchendo Unidade...")
            campo_unidade2.clear()
            campo_unidade2.send_keys(unidade)
            campo_unidade2.send_keys(Keys.TAB)
            WebDriverWait(driver, 10).until(lambda d: campo_unidade.get_attribute('value') != '')
            wait.until(lambda d: campo_carteira2.is_enabled()) 
        
            print("Preenchendo Carteira...")
            campo_carteira2.clear()
            campo_carteira2.send_keys(carteira)
            campo_carteira2.send_keys(Keys.TAB)
        except:
            time.sleep(0.5)
            print("Localizando campo Unidade...")
            campo_unidade = driver.find_element(
            By.XPATH, "//po-lookup[@name='unity']//input[contains(@class, 'po-input')]"
            )

            print("Localizando campo Carteira...")
            campo_carteira = driver.find_element(
            By.XPATH, "//po-lookup[@name='cardNumber']//input[contains(@class, 'po-input')]"
            )
        
            print("Preenchendo Unidade...")
            campo_unidade.clear()
            campo_unidade.send_keys(unidade)
            campo_unidade.send_keys(Keys.TAB)
            WebDriverWait(driver, 10).until(lambda d: campo_unidade.get_attribute('value') != '')
            wait.until(lambda d: campo_carteira.is_enabled()) 
        
            print("Preenchendo Carteira...")
            campo_carteira.clear()
            campo_carteira.send_keys(carteira)
            campo_carteira.send_keys(Keys.TAB)           
        
        print("Clicando em Pesquisar...")
        botao_pesquisar = wait.until(EC.element_to_be_clickable((
            By.XPATH, "//span[contains(@class, 'po-button-label') and text()='Pesquisar']"
        )))
        botao_pesquisar.click()
        try:
            print("Aguardando resultado...")
            mensagem = WebDriverWait(driver, 10).until(EC.visibility_of_element_located((
                By.XPATH, "//div[contains(@class, 'po-toaster-message')]"
                )))
            texto_erro = mensagem.text.strip()
            print(f"Mensagem popup: {texto_erro}")  
          
        except:
            print("Resultado indisponivel, tentando capturar mensagem de erro no pop-up...")
            try:
                mensagem = WebDriverWait(driver, 5).until(EC.visibility_of_element_located((
                By.XPATH, "//div[contains(@class, 'po-toaster-message')]"
                )))
                texto_erro = mensagem.text.strip()
                print(f"Mensagem de erro capturada: {texto_erro}")                   

            except Exception as e_popup:
                print("Nenhum pop-up visível para capturar.")
                
        print("Atualizando registro na base...")
        botao_atualizar = driver.find_element(
            By.XPATH, "//span[@class='po-icon po-icon-refresh po-clickable']"
        )
        botao_atualizar.click()
        print("registro atualizado.")

    except Exception as e:
        print(f"[Erro linha {index+1}] {e}")
        
        
        with open(CAMINHO_LOG, 'a', encoding='utf-8') as f:
            f.write(f"\n[{datetime.datetime.now()}] Erro na linha {index + 1}:\n")
            f.write(f"Unidade: {unidade} | Carteira: {carteira} | Mensagem de erro capturada: {texto_erro}\n")
            f.write(traceback.format_exc())
            f.write("\n" + "="*80 + "\n")
        if texto_erro := "Nenhum pop-up visível para capturar.":
            with open(CAMINHO_ER, 'a', encoding='utf-8') as f:
                f.write(f"{unidade} {carteira}\n")

    finally:
        with open(CAMINHO_REC, 'a', encoding='utf-8') as f:
            f.write(f"\n[{datetime.datetime.now()}] Linha atual: {index + 1} | Unidade: {unidade} | Carteira: {carteira}\n")
