
import math
import re
import numpy as np
import plotly.graph_objects as go
import streamlit as st


def converter_funcao(expressao):

    expressao = expressao.replace(" ", "")
    expressao = expressao.replace("^", "**")
    expressao = expressao.replace("²", "**2")
    expressao = expressao.replace("³", "**3")
    expressao = expressao.replace("sen(", "sin(")
    expressao = expressao.replace("√", "sqrt")

    expressao = re.sub(r"(\d)([xyz])", r"\1*\2", expressao)
    expressao = re.sub(r"([xyz])([xyz])", r"\1*\2", expressao)
    expressao = re.sub(r"(\d)\(", r"\1*(", expressao)
    expressao = re.sub(r"\)([xyz])", r")*\1", expressao)
    expressao = re.sub(r"\)\(", r")*(", expressao)
    expressao = re.sub(r"([xyz])\(", r"\1*(", expressao)

    return expressao


# Modelos de sólidos
solidos = {
    "Personalizado": "",
    "Paraboloide": "x² + y²",
    "Cone": "sqrt(x² + y²)",
    "Sela": "x² - y²",
    "Ondulada": "sin(x)*cos(y)",
    "Plano inclinado": "x + y",
    "Esfera (R=5)": "sqrt(25 - x² - y²)"
}

# Modelos de temperatura
temperaturas = {
    "Personalizada": "",
    "Centro quente": "100 - 5(x² + y²)",
    "Gradiente linear": "30 + 5x",
    "Distribuição radial": "30 + 10sqrt(x² + y²)",
    "Ondas térmicas": "30 + 10sin(x)cos(y)",
    "Temperatura uniforme": "30"
}


def atualizar_solido():
    st.session_state.funcao_solido = solidos[st.session_state.escolha_solido]


def atualizar_temperatura():
    st.session_state.funcao_temperatura = temperaturas[st.session_state.escolha_temperatura]


if "funcao_solido" not in st.session_state:
    st.session_state.funcao_solido = "x² + y²"

if "funcao_temperatura" not in st.session_state:
    st.session_state.funcao_temperatura = "30 + 5z"


st.title("Simulação de distribuição de temperatura")

dimensao = st.radio(
    "Escolha o ambiente:",
    ["ℝ²", "ℝ³"],
    horizontal=True
)

if dimensao == "ℝ³":

    xmax = st.number_input(
        "Tamanho do sólido em X (-X a +X)",
        min_value=0.1,
        max_value=100.0,
        value=10.0,
        step=0.5
    )

    ymax = st.number_input(
        "Tamanho do sólido em Y (-Y a +Y)",
        min_value=0.1,
        max_value=100.0,
        value=10.0,
        step=0.5
    )

    st.selectbox(
        "Escolha um sólido pronto:",
        list(solidos.keys()),
        key="escolha_solido",
        on_change=atualizar_solido
    )

    funcao_solido = st.text_input(
        "Função do sólido (Z)",
        key="funcao_solido"
    )

    st.selectbox(
        "Escolha uma distribuição de temperatura:",
        list(temperaturas.keys()),
        key="escolha_temperatura",
        on_change=atualizar_temperatura
    )

    funcao_temperatura = st.text_input(
        "Função de temperatura (T)",
        key="funcao_temperatura"
    )

    class Solido:

        def __init__(self, func_z, func_t, xmax, ymax, esfera=False):

            self.func_z = converter_funcao(func_z)
            self.func_t = converter_funcao(func_t)

            self.xmax = xmax
            self.ymax = ymax
            self.esfera = esfera

        def plotar(self):

            # Criação das matrizes X e Y
            valores_x = np.linspace(-self.xmax, self.xmax, 100)
            valores_y = np.linspace(-self.ymax, self.ymax, 100)

            X, Y = np.meshgrid(valores_x, valores_y)

            dicionario = {
                "sin": np.sin,
                "cos": np.cos,
                "tan": np.tan,
                "sqrt": np.sqrt,
                "exp": np.exp,
                "log": np.log,
                "abs": np.abs,
                "pi": np.pi,
                "e": np.e,
                "np": np
            }

            try:

                dicionario["x"] = X
                dicionario["y"] = Y

                # Cálculo das superfícies
                with np.errstate(invalid="ignore", divide="ignore"):
                    if self.esfera:
                        Z1 = np.sqrt(25 - X**2 - Y**2)
                        Z2 = -Z1
                    else:
                        Z1 = eval(
                            self.func_z,
                            {"__builtins__": {}},
                            dicionario
                        )

                Z1 = np.broadcast_to(
                    np.asarray(Z1, dtype=float), X.shape
                )

                # Cálculo da temperatura
                dicionario["z"] = Z1

                T1 = eval(
                    self.func_t,
                    {"__builtins__": {}},
                    dicionario
                )

                T1 = np.broadcast_to(
                    np.asarray(T1, dtype=float), X.shape
                )

                if not np.any(np.isfinite(Z1) & np.isfinite(T1)):
                    st.warning("Nenhum ponto válido foi gerado.")
                    return

                fig = go.Figure()

                # Superfície superior ou superfície única
                fig.add_trace(go.Surface(
                    x=X,
                    y=Y,
                    z=Z1,
                    surfacecolor=T1,
                    colorscale="Jet",
                    colorbar=dict(title="Temperatura (°C)"),
                    connectgaps=False
                ))

                # Superfície inferior da esfera
                if self.esfera:

                    dicionario["z"] = Z2

                    T2 = eval(
                        self.func_t,
                        {"__builtins__": {}},
                        dicionario
                    )

                    T2 = np.broadcast_to(
                        np.asarray(T2, dtype=float), X.shape
                    )

                    fig.add_trace(go.Surface(
                        x=X,
                        y=Y,
                        z=Z2,
                        surfacecolor=T2,
                        colorscale="Jet",
                        cmin=np.nanmin(T1),
                        cmax=np.nanmax(T1),
                        showscale=False,
                        connectgaps=False
                    ))

                fig.update_layout(
                    scene=dict(
                        xaxis_title="X",
                        yaxis_title="Y",
                        zaxis_title="Z"
                    )
                )

                st.plotly_chart(fig, use_container_width=True)

            except Exception as erro:
                st.error(f"Erro na expressão digitada: {erro}")

    # Identifica a esfera selecionada sem impedir
    # que o usuário personalize a expressão
    eh_esfera = (
        st.session_state.escolha_solido == "Esfera (R=5)"
        and converter_funcao(funcao_solido) == "sqrt(25-x**2-y**2)"
    )

    meu_solido = Solido(
        funcao_solido,
        funcao_temperatura,
        xmax,
        ymax,
        eh_esfera
    )

    meu_solido.plotar()
