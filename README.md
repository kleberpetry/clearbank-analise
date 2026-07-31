# 💰 ClearBank — Análise Financeira com Python

Projeto final do módulo de Fundamentos de Python para Análise de Dados.
O notebook lê um arquivo CSV de transações bancárias, valida e limpa os
registros, agrupa os dados por mês, calcula métricas financeiras,
sinaliza transações suspeitas e exporta o resultado em JSON.

## 📌 O que o projeto faz

- Lê `transacoes.csv` com o módulo nativo `csv` (`csv.DictReader`) — sem pandas.
- Valida cada linha e descarta silenciosamente registros com:
  - `id` vazio, não numérico ou duplicado;
  - `cliente_id` vazio;
  - `data` fora do formato `AAAA-MM-DD`;
  - `tipo` diferente de `credito`/`debito`;
  - `valor` não numérico ou menor/igual a zero.
- Agrupa as transações por mês (`AAAA-MM`) e calcula:
  quantidade, total de crédito, total de débito, saldo, média,
  maior e menor valor.
- Calcula o período analisado (data mais antiga → mais recente) e a
  quantidade de dias entre elas.
- Sinaliza transações acima de `LIMITE_SUSPEITO = 10000.00`.
- Exibe um relatório formatado no padrão monetário brasileiro (R$ 1.234,56).
- Exporta tudo para `relatorio.json`.

## 📂 Estrutura do repositório