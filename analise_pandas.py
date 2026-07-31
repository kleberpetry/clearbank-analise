"""
analise_pandas.py
Versão alternativa da análise usando pandas.
Reproduz as mesmas regras de validação e as mesmas métricas mensais
da solução nativa (desafio-final.ipynb) e compara os resultados
com o arquivo relatorio.json.

Uso: python analise_pandas.py
"""

import json
import os

import pandas as pd

ARQUIVO_CSV = "transacoes.csv"
ARQUIVO_JSON = "relatorio.json"
LIMITE_SUSPEITO = 10000.00
TIPOS_VALIDOS = ["credito", "debito"]


def carregar_csv(caminho=ARQUIVO_CSV):
    """Lê o CSV como texto puro para poder validar campo a campo."""
    try:
        return pd.read_csv(caminho, dtype=str, keep_default_na=False)
    except FileNotFoundError:
        print(f"❌ Arquivo '{caminho}' não encontrado.")
        return pd.DataFrame()
    except pd.errors.EmptyDataError:
        print(f"⚠️  Arquivo '{caminho}' está vazio.")
        return pd.DataFrame()


def limpar(df):
    """Aplica as mesmas regras de validação da solução nativa."""
    df = df.copy()
    df["id_num"] = pd.to_numeric(df["id"], errors="coerce")
    df["valor_num"] = pd.to_numeric(df["valor"], errors="coerce")
    df["data_dt"] = pd.to_datetime(df["data"], format="%Y-%m-%d", errors="coerce")
    df["cliente_id"] = df["cliente_id"].str.strip()
    df["tipo"] = df["tipo"].str.strip().str.lower()

    valido = (
        df["id_num"].notna()
        & (df["id_num"] % 1 == 0)
        & df["cliente_id"].ne("")
        & df["data_dt"].notna()
        & df["tipo"].isin(TIPOS_VALIDOS)
        & df["valor_num"].notna()
        & (df["valor_num"] > 0)
    )

    limpo = df[valido].drop_duplicates(subset="id_num", keep="first").copy()
    limpo["mes"] = limpo["data_dt"].dt.strftime("%Y-%m")
    return limpo, len(df) - len(limpo)


def resumir(limpo):
    """groupby por mês com as 7 métricas exigidas."""
    grupo = limpo.groupby("mes")["valor_num"]
    creditos = limpo[limpo["tipo"] == "credito"].groupby("mes")["valor_num"].sum()
    debitos = limpo[limpo["tipo"] == "debito"].groupby("mes")["valor_num"].sum()

    resumo = pd.DataFrame({
        "quantidade": grupo.size(),
        "total_credito": creditos,
        "total_debito": debitos,
        "media": grupo.mean(),
        "maior_valor": grupo.max(),
        "menor_valor": grupo.min(),
    }).fillna(0.0)

    resumo["saldo"] = resumo["total_credito"] - resumo["total_debito"]
    colunas = ["quantidade", "total_credito", "total_debito", "saldo",
               "media", "maior_valor", "menor_valor"]
    return resumo[colunas].round(2).sort_index()


def comparar_com_json(resumo):
    """Confere se os números batem com os da solução nativa."""
    if not os.path.exists(ARQUIVO_JSON):
        print("\n⚠️  relatorio.json não encontrado — comparação ignorada.")
        return

    with open(ARQUIVO_JSON, "r", encoding="utf-8") as arquivo:
        nativo = json.load(arquivo)["resumo_mensal"]

    print("\n===== COMPARAÇÃO: pandas x solução nativa =====")
    tudo_igual = True
    for mes, metricas in resumo.iterrows():
        referencia = nativo.get(mes)
        if referencia is None:
            print(f"❌ {mes}: mês ausente no relatorio.json")
            tudo_igual = False
            continue
        iguais = all(
            abs(float(metricas[chave]) - float(referencia[chave])) < 0.01
            for chave in referencia
        )
        tudo_igual &= iguais
        print(f"{'✅' if iguais else '❌'} {mes}: {'valores idênticos' if iguais else 'divergência!'}")

    print("\n🎯 Resultado final:",
          "os dois métodos produzem os MESMOS valores." if tudo_igual
          else "há divergências entre os métodos.")


def main():
    df = carregar_csv()
    if df.empty:
        return

    limpo, invalidas = limpar(df)

    print("===== ANÁLISE COM PANDAS =====")
    print(f"Total de linhas lidas: {len(df)}")
    print(f"Linhas válidas: {len(limpo)}")
    print(f"Linhas inválidas: {invalidas}")
    print(f"Período: {limpo['data_dt'].min().date()} → {limpo['data_dt'].max().date()} "
          f"({(limpo['data_dt'].max() - limpo['data_dt'].min()).days} dias)")

    resumo = resumir(limpo)
    print("\n===== RESUMO MENSAL (pandas) =====")
    print(resumo.to_string())

    suspeitas = limpo[limpo["valor_num"] > LIMITE_SUSPEITO]
    print("\n===== TRANSAÇÕES SUSPEITAS (pandas) =====")
    if suspeitas.empty:
        print("Nenhuma transação suspeita encontrada.")
    else:
        print(suspeitas[["id", "cliente_id", "data", "valor_num"]].to_string(index=False))

    comparar_com_json(resumo)


if __name__ == "__main__":
    main()
