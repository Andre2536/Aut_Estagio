import pandas as pd

CAMINHO_ER = r'C:\Users\andre.cmartins\Documents\Teste_aut\refazer.log'

try:
    df = pd.read_csv(CAMINHO_ER, sep=r"\s+", header=None, names=["col1", "col2"])
    print(df.head())

    print("\nColunas disponíveis no arquivo:")
    print(df.columns)

except FileNotFoundError:
    print(f"Arquivo '{CAMINHO_ER}' não encontrado. Verifique o caminho.")
except Exception as e:
    print(f"Ocorreu um erro ao ler o arquivo: {e}")
