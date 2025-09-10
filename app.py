import streamlit as st
import requests
import pandas as pd
from scipy.stats import poisson
import matplotlib.pyplot as plt

# ---------------------
# CONFIGURAÇÃO
# ---------------------
API_KEY = "99053e19a69a0d4f9b850170b1cf4059"
LIGA_ID = 39  # Premier League
HEADERS = {"x-apisports-key": API_KEY}

st.set_page_config(page_title="Previsor de Resultados - Premier League", layout="wide")
st.title("⚽ Previsor de Resultados - Premier League")

# ---------------------
# BUSCAR JOGOS AO VIVO
# ---------------------
st.subheader("Jogos ao vivo")
url_live = f"https://v3.football.api-sports.io/fixtures?league={LIGA_ID}&season=2025&live=all"
resposta = requests.get(url_live, headers=HEADERS).json()

if resposta['response']:
    jogos_live = []
    for jogo in resposta['response']:
        home = jogo['teams']['home']['name']
        away = jogo['teams']['away']['name']
        golos_home = jogo['goals']['home']
        golos_away = jogo['goals']['away']
        status = jogo['fixture']['status']['long']
        jogos_live.append([home, away, golos_home, golos_away, status])
    df_live = pd.DataFrame(jogos_live, columns=['Casa', 'Fora', 'Golos Casa', 'Golos Fora', 'Estado'])
    st.dataframe(df_live)
else:
    st.info("Não há jogos ao vivo neste momento.")

# ---------------------
# SIMULAÇÃO DE DADOS HISTÓRICOS
# ---------------------
st.subheader("Simulação de dados históricos")
historico = pd.DataFrame({
    'equipa': ['Arsenal', 'Manchester City', 'Liverpool', 'Chelsea', 'Tottenham'],
    'media_golos_marcados': [2.5, 2.8, 2.2, 1.9, 2.1],
    'media_golos_sofridos': [0.9, 1.0, 1.2, 1.5, 1.3]
})

# ---------------------
# SELEÇÃO DE EQUIPAS
# ---------------------
equipas = historico['equipa'].tolist()
equipa_casa = st.selectbox("Escolhe a equipa da casa:", equipas)
equipa_fora = st.selectbox("Escolhe a equipa visitante:", equipas)

# ---------------------
# CÁLCULO DE PROBABILIDADES POISSON
# ---------------------
def calcular_probabilidades(casa, fora):
    media_casa = historico.loc[historico['equipa']==casa, 'media_golos_marcados'].values[0]
    media_fora = historico.loc[historico['equipa']==fora, 'media_golos_marcados'].values[0]
    sofridos_casa = historico.loc[historico['equipa']==casa, 'media_golos_sofridos'].values[0]
    sofridos_fora = historico.loc[historico['equipa']==fora, 'media_golos_sofridos'].values[0]

    golos_esperados_casa = (media_casa + sofridos_fora) / 2
    golos_esperados_fora = (media_fora + sofridos_casa) / 2

    max_golos = 5
    prob_casa, prob_empate, prob_fora = 0, 0, 0

    for i in range(max_golos+1):
        for j in range(max_golos+1):
            p = poisson.pmf(i, golos_esperados_casa) * poisson.pmf(j, golos_esperados_fora)
            if i > j:
                prob_casa += p
            elif i == j:
                prob_empate += p
            else:
                prob_fora += p

    return prob_casa, prob_empate, prob_fora

if st.button("Calcular Probabilidades"):
    prob_casa, prob_empate, prob_fora = calcular_probabilidades(equipa_casa, equipa_fora)
    st.subheader("🔮 Previsão de Probabilidades")
    st.write(f"✅ Vitória do **{equipa_casa}**: {prob_casa:.1%}")
    st.write(f"➖ Empate: {prob_empate:.1%}")
    st.write(f"🚨 Vitória do **{equipa_fora}**: {prob_fora:.1%}")

    fig, ax = plt.subplots()
    ax.bar(["Vitória Casa", "Empate", "Vitória Fora"], [prob_casa, prob_empate, prob_fora], color=["green", "gray", "red"])
    ax.set_ylabel("Probabilidade")
    ax.set_title(f"Probabilidades: {equipa_casa} vs {equipa_fora}")
    st.pyplot(fig)
