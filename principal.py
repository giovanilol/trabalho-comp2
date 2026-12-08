
import math
import re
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


#modelos de sólidos
solidos = {
    "Personalizado": "",
    "Paraboloide": "x² + y²",
    "Cone": "sqrt(x² + y²)",
    "Sela": "x² - y²",
    "Ondulada": "sin(x)*cos(y)",
    "Plano inclinado": "x + y"
}

#modelos de temperatura
temperaturas = {
    "Personalizada": "",
    "Centro quente": "100 - 5(x² + y²)",
    "Gradiente linear": "30 + 5x",
    "Distribuição radial": "30 + 10sqrt(x² + y²)",
    "Ondas térmicas": "30 + 10sin(x)cos(y)",
    "Temperatura uniforme": "30"
}


#atualização das funções ao selecionar um modelo
def atualizar_solido():
    st.session_state.funcao_solido = solidos[st.session_state.escolha_solido]

def atualizar_temperatura():
    st.session_state.funcao_temperatura = temperaturas[st.session_state.escolha_temperatura]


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

    # Escolha do sólido
    st.selectbox(
        "Escolha um sólido pronto:",
        list(solidos.keys()),
        key="escolha_solido",
        on_change=atualizar_solido
    )

    funcao_solido = st.text_input(
        "Função do sólido (Z)",
        value="x² + y²",
        key="funcao_solido"
    )

    # Escolha da temperatura
    st.selectbox(
        "Escolha uma distribuição de temperatura:",
        list(temperaturas.keys()),
        key="escolha_temperatura",
        on_change=atualizar_temperatura
    )

    funcao_temperatura = st.text_input(
        "Função de temperatura (T)",
        value="30 + 5z",
        key="funcao_temperatura"
    )

    class Solido:

        def __init__(self, func_z, func_t, xmax, ymax):

            self.func_z = converter_funcao(func_z)
            self.func_t = converter_funcao(func_t)

            self.xmax = xmax
            self.ymax = ymax

        def plotar(self):

            x = []
            y = []
            z = []
            temperatura = []

            dicionario = {
                "math": math,
                "sin": math.sin,
                "cos": math.cos,
                "tan": math.tan,
                "sqrt": math.sqrt,
                "exp": math.exp,
                "log": math.log,
                "abs": abs,
                "pi": math.pi,
                "e": math.e
            }

            for i in range(100):
                for j in range(100):

                    xi = -self.xmax + (2 * self.xmax * i / 99)
                    yi = -self.ymax + (2 * self.ymax * j / 99)

                    try:

                        dicionario["x"] = xi
                        dicionario["y"] = yi

                        zi = eval(self.func_z, dicionario)

                        if isinstance(zi, complex) or math.isnan(zi) or math.isinf(zi):
                            continue

                        dicionario["z"] = zi
                        ti = eval(self.func_t, dicionario)

                        if isinstance(ti, complex) or math.isnan(ti) or math.isinf(ti):
                            continue

                        x.append(float(xi))
                        y.append(float(yi))
                        z.append(float(zi))
                        temperatura.append(float(ti))

                    except (ValueError, ZeroDivisionError, OverflowError):
                        continue

                    except Exception as erro:
                        st.error(f"Erro na expressão digitada: {erro}")
                        return

            if not x:
                st.warning("Nenhum ponto válido foi gerado nesse intervalo")
                return

            fig = go.Figure(
                data=[go.Scatter3d(
                    x=x,
                    y=y,
                    z=z,
                    mode="markers",
                    marker=dict(
                        size=3,
                        color=temperatura,
                        colorscale="Jet",
                        colorbar=dict(title="Temperatura (°C)")
                    )
                )]
            )

            fig.update_layout(
                scene=dict(
                    xaxis_title="X",
                    yaxis_title="Y",
                    zaxis_title="Z"
                )
            )

            st.plotly_chart(fig, use_container_width=True)

    meu_solido = Solido(funcao_solido, funcao_temperatura, xmax, ymax)
    meu_solido.plotar()
