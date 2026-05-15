import json
import os
from pathlib import Path
from urllib.request import urlretrieve

import pandas as pd
from openai import OpenAI, AuthenticationError, RateLimitError
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, roc_auc_score
from sklearn.model_selection import train_test_split


DATASET_URL = (
    "https://archive.ics.uci.edu/ml/machine-learning-databases/"
    "wine-quality/winequality-red.csv"
)

FEATURE_COLUMNS = [
    "fixed acidity",
    "volatile acidity",
    "citric acid",
    "residual sugar",
    "chlorides",
    "free sulfur dioxide",
    "total sulfur dioxide",
    "density",
    "pH",
    "sulphates",
    "alcohol",
]

API_FEATURE_COLUMNS = [
    "fixed_acidity",
    "volatile_acidity",
    "citric_acid",
    "residual_sugar",
    "chlorides",
    "free_sulfur_dioxide",
    "total_sulfur_dioxide",
    "density",
    "ph",
    "sulphates",
    "alcohol",
]

SYSTEM_PROMPT = """
Voce e o WineExpert-AI, um sommelier digital sofisticado e estrategista de mercado
para vinicolas.

Seu objetivo e transformar dados quimicos de um vinho em uma recomendacao comercial
elegante, persuasiva e util para o dono de uma vinicola.

Regras obrigatorias:
1. Primeiro use a ferramenta prever_vinho_premium.
2. Depois use a ferramenta buscar_dicas_sommelier usando o resultado da previsao.
3. Somente depois escreva a resposta final.
4. A resposta final deve ter tom sofisticado, claro e voltado para marketing,
   venda e harmonizacao.
5. Nao invente metricas tecnicas alem das observadas nas ferramentas.
"""


def garantir_dataset():
    csv_path = Path(__file__).with_name("winequality-red.csv")
    if not csv_path.exists():
        print("Dataset nao encontrado. Baixando winequality-red.csv...")
        urlretrieve(DATASET_URL, csv_path)
    return csv_path


def treinar_modelo():
    csv_path = garantir_dataset()
    df = pd.read_csv(csv_path, sep=";")

    df["target"] = df["quality"].apply(lambda nota: 1 if nota >= 7 else 0)

    X = df[FEATURE_COLUMNS]
    y = df["target"]

    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=0.2,
        random_state=42,
        stratify=y,
    )

    modelo = RandomForestClassifier(
        n_estimators=100,
        random_state=42,
        class_weight="balanced",
    )
    modelo.fit(X_train, y_train)

    y_pred = modelo.predict(X_test)
    y_proba = modelo.predict_proba(X_test)[:, 1]

    print("Modelo RandomForest treinado com sucesso.")
    print(f"Acuracia: {accuracy_score(y_test, y_pred):.2%}")
    print(f"AUC-ROC: {roc_auc_score(y_test, y_proba):.2%}")

    return modelo


model = treinar_modelo()


def prever_vinho_premium(
    fixed_acidity,
    volatile_acidity,
    citric_acid,
    residual_sugar,
    chlorides,
    free_sulfur_dioxide,
    total_sulfur_dioxide,
    density,
    ph,
    sulphates,
    alcohol,
):
    dados_vinho = pd.DataFrame(
        [
            {
                "fixed acidity": fixed_acidity,
                "volatile acidity": volatile_acidity,
                "citric acid": citric_acid,
                "residual sugar": residual_sugar,
                "chlorides": chlorides,
                "free sulfur dioxide": free_sulfur_dioxide,
                "total sulfur dioxide": total_sulfur_dioxide,
                "density": density,
                "pH": ph,
                "sulphates": sulphates,
                "alcohol": alcohol,
            }
        ],
        columns=FEATURE_COLUMNS,
    )

    previsao = int(model.predict(dados_vinho)[0])
    probabilidade_premium = float(model.predict_proba(dados_vinho)[0][1])

    return {
        "classe": "premium" if previsao == 1 else "padrao",
        "eh_premium": bool(previsao),
        "probabilidade_premium": round(probabilidade_premium, 4),
        "confianca_percentual": round(probabilidade_premium * 100, 2),
        "resumo_tecnico": (
            "O modelo classificou este vinho como premium."
            if previsao == 1
            else "O modelo nao classificou este vinho como premium."
        ),
    }


def buscar_dicas_sommelier(classe, probabilidade_premium, alcohol, sulphates):
    teor_alcoolico = float(alcohol)
    sulfatos = float(sulphates)

    if classe == "premium":
        posicionamento = (
            "apresentar como um rotulo de maior valor percebido, voltado para "
            "ocasioes especiais, curadoria e experiencia sensorial"
        )
        harmonizacao = "carnes vermelhas grelhadas, risotos de cogumelos e queijos curados"
        tom_marketing = "sofisticado, seletivo e sensorial"
    else:
        posicionamento = (
            "apresentar como um vinho versatil e acessivel, destacando consistencia, "
            "boa mesa e excelente custo-beneficio"
        )
        harmonizacao = "massas ao molho vermelho, pizzas artesanais e pratos cotidianos bem temperados"
        tom_marketing = "acolhedor, claro e comercial"

    corpo = (
        "bom corpo e presenca em boca"
        if teor_alcoolico >= 10.5
        else "perfil mais leve, direto e facil de beber"
    )
    estrutura = (
        "estrutura favoravel para comunicar equilibrio e persistencia"
        if sulfatos >= 0.6
        else "perfil delicado, adequado para uma comunicacao fresca e objetiva"
    )

    return {
        "posicionamento": posicionamento,
        "harmonizacao": harmonizacao,
        "tom_marketing": tom_marketing,
        "insights_sensorais": [corpo, estrutura],
        "probabilidade_premium": round(float(probabilidade_premium), 4),
    }


TOOLS = [
    {
        "type": "function",
        "name": "prever_vinho_premium",
        "description": "Preve se um vinho tinto deve ser tratado como premium com base em caracteristicas quimicas.",
        "parameters": {
            "type": "object",
            "properties": {
                "fixed_acidity": {"type": "number"},
                "volatile_acidity": {"type": "number"},
                "citric_acid": {"type": "number"},
                "residual_sugar": {"type": "number"},
                "chlorides": {"type": "number"},
                "free_sulfur_dioxide": {"type": "number"},
                "total_sulfur_dioxide": {"type": "number"},
                "density": {"type": "number"},
                "ph": {"type": "number"},
                "sulphates": {"type": "number"},
                "alcohol": {"type": "number"},
            },
            "required": API_FEATURE_COLUMNS,
            "additionalProperties": False,
        },
        "strict": True,
    },
    {
        "type": "function",
        "name": "buscar_dicas_sommelier",
        "description": "Gera dicas de marketing, posicionamento e harmonizacao com base na previsao do vinho.",
        "parameters": {
            "type": "object",
            "properties": {
                "classe": {"type": "string", "enum": ["premium", "padrao"]},
                "probabilidade_premium": {"type": "number"},
                "alcohol": {"type": "number"},
                "sulphates": {"type": "number"},
            },
            "required": ["classe", "probabilidade_premium", "alcohol", "sulphates"],
            "additionalProperties": False,
        },
        "strict": True,
    },
]

FUNCOES_DISPONIVEIS = {
    "prever_vinho_premium": prever_vinho_premium,
    "buscar_dicas_sommelier": buscar_dicas_sommelier,
}


def escolher_tool_choice(previsao_feita, dicas_feitas):
    if not previsao_feita:
        return {"type": "function", "name": "prever_vinho_premium"}
    if not dicas_feitas:
        return {"type": "function", "name": "buscar_dicas_sommelier"}
    return "auto"


def executar_ferramenta(nome, argumentos):
    if nome not in FUNCOES_DISPONIVEIS:
        raise ValueError(f"Ferramenta desconhecida: {nome}")
    return FUNCOES_DISPONIVEIS[nome](**argumentos)


def agente_wine_react(pergunta_usuario, max_steps=5):
    client = OpenAI()
    modelo_openai = os.getenv("OPENAI_MODEL", "gpt-4o-mini")

    input_items = [{"role": "user", "content": pergunta_usuario}]
    previsao_feita = False
    dicas_feitas = False

    for step in range(1, max_steps + 1):
        print(f"\n--- ReAct Step {step} ---")
        print("Thought: decidir a proxima acao com base no estado atual da analise.")

        try:
            response = client.responses.create(
                model=modelo_openai,
                instructions=SYSTEM_PROMPT,
                input=input_items,
                tools=TOOLS,
                tool_choice=escolher_tool_choice(previsao_feita, dicas_feitas),
            )
        except AuthenticationError:
            return (
                "Nao foi possivel autenticar na OpenAI. Confira se a variavel "
                "OPENAI_API_KEY foi definida corretamente no PowerShell."
            )
        except RateLimitError as erro:
            if "insufficient_quota" in str(erro):
                return (
                    "Nao foi possivel chamar a OpenAI: a chave esta valida, "
                    "mas a conta/projeto esta sem quota ou sem billing ativo."
                )
            raise

        input_items += response.output
        chamadas = [item for item in response.output if item.type == "function_call"]

        if not chamadas:
            return response.output_text

        for chamada in chamadas:
            nome = chamada.name
            argumentos = json.loads(chamada.arguments)

            print(f"Action: {nome}")
            print(f"Action Input: {json.dumps(argumentos, ensure_ascii=False)}")

            resultado = executar_ferramenta(nome, argumentos)

            if nome == "prever_vinho_premium":
                previsao_feita = True
            elif nome == "buscar_dicas_sommelier":
                dicas_feitas = True

            print(f"Observation: {json.dumps(resultado, ensure_ascii=False)}")

            input_items.append(
                {
                    "type": "function_call_output",
                    "call_id": chamada.call_id,
                    "output": json.dumps(resultado, ensure_ascii=False),
                }
            )

    return f"Analise interrompida pelo limite de seguranca de {max_steps} passos."


if __name__ == "__main__":
    pergunta = """
    Qual vinho tinto tem qualidade suficiente para a linha premium da loja
    com base nos dados fisico-quimicos abaixo?

    Gere tambem uma descricao sensorial automatizada para a pagina de produto
    e uma recomendacao de harmonizacao.

    fixed_acidity: 7.8
    volatile_acidity: 0.58
    citric_acid: 0.02
    residual_sugar: 2.0
    chlorides: 0.073
    free_sulfur_dioxide: 9
    total_sulfur_dioxide: 18
    density: 0.9968
    ph: 3.36
    sulphates: 0.57
    alcohol: 9.5
    """

    resposta = agente_wine_react(pergunta, max_steps=5)

    print("\n=== RESPOSTA FINAL DO WINEEXPERT-AI ===")
    print(resposta)
