import pandas as pd
import plotly.express as px
import streamlit as st

#configurações da página
st.set_page_config(page_title="Dashboard de Análise de Salários na Área de Dados"
                   , layout="wide",
                   page_icon=":bar_chart:")

#dados
df = pd.read_csv("https://raw.githubusercontent.com/vqrca/dashboard_salarios_dados/refs/heads/main/dados-imersao-final.csv")
#configuração barra lateral
st.sidebar.header("🔍Filtros")

#filtro ano
anos_disponiveis = sorted(df['ano'].unique())
anos_selecionados = st.sidebar.multiselect('ano', anos_disponiveis, 
                                           default=anos_disponiveis)
#filtro senioridade
senioridades_disponiveis = sorted(df['senioridade'].unique())
senioridades_selecionadas = st.sidebar.multiselect("senioridade", senioridades_disponiveis, 
                                                  default=senioridades_disponiveis)

#filtro por tipo de contrato
contratos_disponiveis = sorted(df['contrato'].unique())
contratos_selecionados = st.sidebar.multiselect('contrato', contratos_disponiveis, 
                                                default = contratos_disponiveis)
#filtro tamanho da empresa
tamanhos_disponiveis = sorted(df['tamanho_empresa'].unique()) 
tamanhos_selecionados = st.sidebar.multiselect('tamanho_empresa', tamanhos_disponiveis, 
                                                default = tamanhos_disponiveis)

#Filtragem de dados
df_filtrado = df[(df['ano'].isin(anos_selecionados)) &
                    (df['senioridade'].isin(senioridades_selecionadas)) &
                    (df['contrato'].isin(contratos_selecionados)) &
                    (df['tamanho_empresa'].isin(tamanhos_selecionados))
                 
                 ]

#Conteúdo do dashboard
st.title("💼 Dashboard de Análise de Salários na Área de Dados")
st.markdown("Este dashboard apresenta uma análise dos salários na área de dados com base em diversos filtros selecionáveis na barra lateral. Utilize os filtros para explorar os dados conforme suas preferências.")

#métricas
st.subheader("📊 Métricas gerais (Salário Anual em USD)")

if not df_filtrado.empty:
    salario_medio = df_filtrado['usd'].mean()
    salario_maximo = df_filtrado['usd'].max()
    salario_minimo = df_filtrado['usd'].min()
    total_registros = df_filtrado.shape[0]
    cargo_mais_frequente = df_filtrado['cargo'].mode()[0]

else:
    salario_medio = 0
    salario_maximo = 0
    salario_minimo = 0
    total_registros = 0
    cargo_mais_frequente = ""

col1,col2,col3,col4,col5 = st.columns(5)
col1.metric("Salário Médio (USD)", f"${salario_medio:,.2f}")
col2.metric("Salário Máximo (USD)", f"${salario_maximo:,.2f}")
col3.metric("Salário Mínimo (USD)", f"${salario_minimo:,.2f}")
col4.metric("Total de Registros", f"{total_registros}")
col5.metric("Cargo Mais Frequente", f"{cargo_mais_frequente}")

st.markdown("---")

# --- Análises Visuais com Plotly ---
st.subheader("Gráficos")

col_graf1, col_graf2 = st.columns(2)

with col_graf1:
    if not df_filtrado.empty:
        top_cargos = df_filtrado.groupby('cargo')['usd'].mean().nlargest(10).sort_values(ascending=True).reset_index()
        grafico_cargos = px.bar(
            top_cargos,
            x='usd',
            y='cargo',
            orientation='h',
            title="Top 10 cargos por salário médio",
            labels={'usd': 'Média salarial anual (USD)', 'cargo': ''}
        )
        grafico_cargos.update_layout(title_x=0.1, yaxis={'categoryorder':'total ascending'})
        st.plotly_chart(grafico_cargos, use_container_width=True)
    else:
        st.warning("Nenhum dado para exibir no gráfico de cargos.")

with col_graf2:
    if not df_filtrado.empty:
        grafico_hist = px.histogram(
            df_filtrado,
            x='usd',
            nbins=30,
            title="Distribuição de salários anuais",
            labels={'usd': 'Faixa salarial (USD)', 'count': ''}
        )
        grafico_hist.update_layout(title_x=0.1)
        st.plotly_chart(grafico_hist, use_container_width=True)
    else:
        st.warning("Nenhum dado para exibir no gráfico de distribuição.")

col_graf3, col_graf4 = st.columns(2)

with col_graf3:
    if not df_filtrado.empty:
        remoto_contagem = df_filtrado['remoto'].value_counts().reset_index()
        remoto_contagem.columns = ['tipo_trabalho', 'quantidade']
        grafico_remoto = px.pie(
            remoto_contagem,
            names='tipo_trabalho',
            values='quantidade',
            title='Proporção dos tipos de trabalho',
            hole=0.5
        )
        grafico_remoto.update_traces(textinfo='percent+label')
        grafico_remoto.update_layout(title_x=0.1)
        st.plotly_chart(grafico_remoto, use_container_width=True)
    else:
        st.warning("Nenhum dado para exibir no gráfico dos tipos de trabalho.")

with col_graf4:
    if not df_filtrado.empty:
        df_ds = df_filtrado[df_filtrado['cargo'] == 'Data Scientist']
        media_ds_pais = df_ds.groupby('residencia_iso3')['usd'].mean().reset_index()
        grafico_paises = px.choropleth(media_ds_pais,
            locations='residencia_iso3',
            color='usd',
            color_continuous_scale='rdylgn',
            title='Salário médio de Cientista de Dados por país',
            labels={'usd': 'Salário médio (USD)', 'residencia_iso3': 'País'})
        grafico_paises.update_layout(title_x=0.1)
        st.plotly_chart(grafico_paises, use_container_width=True)
    else:
        st.warning("Nenhum dado para exibir no gráfico de países.")

# --- Tabela de Dados Detalhados ---
st.subheader("Dados Detalhados")
st.dataframe(df_filtrado)
     