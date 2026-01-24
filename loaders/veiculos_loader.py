import pandas as pd

def load_veiculos(path="data/veiculos.csv"):
    df = pd.read_csv(path)
    return df
