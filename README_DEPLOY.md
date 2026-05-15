# Deploy do WineExpert-AI

Este projeto pode ser publicado no Streamlit Community Cloud para contar como bonus de interface/deploy.

## Arquivos principais

- `interface_wineexpert.py`: app Streamlit
- `t7_wineexpert_completo.py`: modelo ML, ferramentas e agente ReAct
- `winequality-red.csv`: dataset
- `requirements.txt`: dependencias do deploy

## Como publicar no Streamlit Community Cloud

1. Suba estes arquivos para um repositorio no GitHub.
2. Acesse `https://share.streamlit.io`.
3. Clique em `Create app`.
4. Escolha o repositorio, a branch e o arquivo principal:

```text
interface_wineexpert.py
```

5. Em `Advanced settings`, adicione o secret:

```toml
OPENAI_API_KEY = "cole_sua_chave_aqui"
```

6. Clique em `Deploy`.

## Rodar localmente

```powershell
cd C:\Users\thiag\Downloads\cayoV2
$env:OPENAI_API_KEY="cole_sua_chave_aqui"
c:\python313\python.exe -m streamlit run interface_wineexpert.py
```

Abra:

```text
http://localhost:8501
```
