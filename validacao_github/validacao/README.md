# Verificação numérica do NutriDisco

Materiais complementares da monografia (Apêndice C). Os scripts conferem a tabela de referência embutida no aplicativo.

## Arquivos

- `validacao.py`: executa as verificações V1 (tabela de peso contra a SESAI), V2 (integridade do arquivo de carga) e V3 (fronteiras entre o aplicativo e o disco).
- `tabela_sesai_peso.csv`: tabela SESAI de peso para a idade (meninos e meninas, 0 a 59 meses; escores z −3, −2 e +2).
- `resultados/`: saídas da última execução (`resumo_validacao.json` e `fronteira_peso_por_linha.csv`).

## Como executar

Na raiz do repositório, com Python 3 (sem dependências externas):

```
python3 validacao_github/validacao/validacao.py app/src/main/assets/database/seed_nutridisco.sql validacao_github/validacao/tabela_sesai_peso.csv validacao_github/validacao/resultados```
