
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

    expressao = re.sub(
        r"(\d)(sin|cos|tan|sqrt|exp|log)",
        r"\1*\2",
        expressao
    )

    expressao = re.sub(r"\)(sin|cos|tan|sqrt|exp|log)", r")*\1", expressao)

    expressao = re.sub(r"(\d)\(", r"\1*(", expressao)
    expressao = re.sub(r"\)([xyz])", r")*\1", expressao)
    expressao = re.sub(r"\)\(", r")*(", expressao)
    expressao = re.sub(r"([xyz])\(", r"\1*(", expressao)

    return expressao


# Modelos de sólidos
solidos = {
    "Personalizado": "",
    "Paraboloide": "x**2 + y**2",
    "Cone": "sqrt(x**2 + y**2)",
    "Sela": "x**2 - y**2",
    "Ondulada": "sin(x)*cos(y)",
    "Plano inclinado": "x + y",
    "Esfera": "esfera"
}

# Modelos de temperatura
temperaturas = {
    "Personalizada": "",
    "Centro quente": "100 - 5(x**2 + y**2)",
    "Gradiente linear": "30 + 5x",
    "Distribuição radial": "30 + 10sqrt(x**2 + y**2)",
    "Ondas térmicas": "30 + 10*sin(x)*cos(y)",
    "Temperatura uniforme": "30"
}


def atualizar_solido():

    escolhido = st.session_state.escolha_solido

    if escolhido != "Personalizado":
        st.session_state.funcao_solido = solidos[escolhido]


def atualizar_temperatura():

    escolhido = st.session_state.escolha_temperatura

    if escolhido != "Personalizada":
        st.session_state.funcao_temperatura = temperaturas[escolhido]


# Valores iniciais
if "funcao_solido" not in st.session_state:
    st.session_state.funcao_solido = ""

if "funcao_temperatura" not in st.session_state:
    st.session_state.funcao_temperatura = ""


st.title("Simulação de distribuição de temperatura")

dimensao = st.radio(
    "Escolha o ambiente:",
    ["ℝ²", "ℝ³"],
    horizontal=True
)


# ==========================================
# AMBIENTE 2D
# ==========================================

if dimensao == "ℝ²":

    xmax = st.number_input(
        "Tamanho do ambiente em X (-X a +X)",
        min_value=0.1,
        max_value=100.0,
        value=10.0,
        step=0.5
    )

    ymax = st.number_input(
        "Tamanho do ambiente em Y (-Y a +Y)",
        min_value=0.1,
        max_value=100.0,
        value=10.0,
        step=0.5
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

    valores_x = np.linspace(-xmax, xmax, 100)
    valores_y = np.linspace(-ymax, ymax, 100)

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
        "e": np.e
    }

    try:

        dicionario["x"] = X
        dicionario["y"] = Y
        dicionario["z"] = np.zeros_like(X)

        T = eval(
            converter_funcao(funcao_temperatura),
            {"__builtins__": {}},
            dicionario
        )

        T = np.broadcast_to(
            np.asarray(T, dtype=float),
            X.shape
        )

        fig = go.Figure(
            data=[go.Heatmap(
                x=valores_x,
                y=valores_y,
                z=T,
                colorscale="Jet",
                colorbar=dict(
                    title="Temperatura (°C)"
                )
            )]
        )

        fig.update_layout(
            xaxis_title="X",
            yaxis_title="Y"
        )

        st.plotly_chart(fig, use_container_width=True)

    except Exception as erro:
        st.error(f"Erro na expressão digitada: {erro}")


# ==========================================
# AMBIENTE 3D
# ==========================================

elif dimensao == "ℝ³":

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

        def __init__(self, func_z, func_t, xmax, ymax, tipo):

            self.func_z = converter_funcao(func_z)
            self.func_t = converter_funcao(func_t)

            self.xmax = xmax
            self.ymax = ymax
            self.tipo = tipo

        def plotar(self):

            dicionario = {
                "sin": np.sin,
                "cos": np.cos,
                "tan": np.tan,
                "sqrt": np.sqrt,
                "exp": np.exp,
                "log": np.log,
                "abs": np.abs,
                "pi": np.pi,
                "e": np.e
            }

            try:

                if self.tipo == "Esfera":

                    theta = np.linspace(0, np.pi, 100)
                    phi = np.linspace(0, 2*np.pi, 100)

                    THETA, PHI = np.meshgrid(theta, phi)

                    R = 5

                    X = R * np.sin(THETA) * np.cos(PHI)
                    Y = R * np.sin(THETA) * np.sin(PHI)
                    Z = R * np.cos(THETA)

                else:

                    valores_x = np.linspace(
                        -self.xmax, self.xmax, 100
                    )

                    valores_y = np.linspace(
                        -self.ymax, self.ymax, 100
                    )

                    X, Y = np.meshgrid(valores_x, valores_y)

                    dicionario["x"] = X
                    dicionario["y"] = Y

                    with np.errstate(invalid="ignore", divide="ignore"):
                        Z = eval(
                            self.func_z,
                            {"__builtins__": {}},
                            dicionario
                        )

                    Z = np.broadcast_to(
                        np.asarray(Z, dtype=float),
                        X.shape
                    )

                    # Limita o paraboloide a uma base circular
                    if self.tipo == "Paraboloide":

                        R = min(self.xmax, self.ymax)

                        Z = np.where(
                            X**2 + Y**2 <= R**2,
                            Z,
                            np.nan
                        )

                # Cálculo da temperatura
                dicionario["x"] = X
                dicionario["y"] = Y
                dicionario["z"] = Z

                with np.errstate(invalid="ignore", divide="ignore"):
                    T = eval(
                        self.func_t,
                        {"__builtins__": {}},
                        dicionario
                    )

                T = np.broadcast_to(
                    np.asarray(T, dtype=float),
                    X.shape
                )

                fig = go.Figure(
                    data=[go.Surface(
                        x=X,
                        y=Y,
                        z=Z,
                        surfacecolor=T,
                        colorscale="Jet",
                        colorbar=dict(
                            title="Temperatura (°C)"
                        )
                    )]
                )

                fig.update_layout(
                    scene=dict(
                        xaxis_title="X",
                        yaxis_title="Y",
                        zaxis_title="Z",
                        aspectmode="data"
                    )
                )

                st.plotly_chart(
                    fig,
                    use_container_width=True
                )

            except Exception as erro:

                st.error(f"Erro na expressão digitada: {erro}")


    meu_solido = Solido(
        funcao_solido,
        funcao_temperatura,
        xmax,
        ymax,
        st.session_state.escolha_solido
    )

    meu_solido.plotar()
