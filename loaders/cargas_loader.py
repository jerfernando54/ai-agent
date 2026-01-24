import pandas as pd

def load_cargas(path="data/cargas.csv"):
    df = pd.read_csv(path)
    return df
