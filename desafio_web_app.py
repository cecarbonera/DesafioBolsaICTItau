# Importações de módulos e bibliotecas necessárias para o aplicativo Streamlit
import desafio_env_var, re

# Importa o módulo streamlit com o alias st
import streamlit as st

# Importa o módulo requests
import requests

# Importa o módulo json
import json

# Filtra warnings
import warnings
warnings.filterwarnings('ignore')

# Configurando o título da página e outras configurações (favicon)
st.set_page_config(page_title="Desafio ICT Itaú", page_icon=":100:", layout="centered")

# Define o título do aplicativo Streamlit
st.title('_:green[Desafio ICT Itaú]_')
st.title('_:blue[Busca com IA Generativa e RAG]_')

def formatar_texto(texto):
    if not texto:
        return ""

    # 1. Substitui as tags <br> (com ou sem espaço/barra) por \n
    # O regex r'<br\s*/?>' pega <br>, <br/> e <br />
    texto_processado = re.sub(r'<br\s*/?>', '\n', texto, flags = re.IGNORECASE)

    # 2. Corrige o problema de blocos de código colados
    # Se o texto começa com 'cpp' ou outra linguagem, envolvemos em blocos de código
    linguagens_comuns = ['cpp', 'python', 'javascript', 'sql', 'html', 'java']
    
    for lang in linguagens_comuns:
        if texto_processado.strip().startswith(lang):
            # Remove o nome da linguagem do início e envelopa com crases
            conteudo_codigo = texto_processado.strip()[len(lang):].strip()
            return f"```{lang}\n{conteudo_codigo}\n```"

    return texto_processado

# Cria uma caixa de texto para entrada de perguntas
question = st.text_input("Digite Uma Pergunta para Consulta:", "")

# Verifica se o botão "Perguntar" foi clicado
if st.button("Perguntar"):    
    # Exibe a pergunta feita
    st.write("A pergunta enviada foi: \"", question + "\"")
    
    # Limpar a resposta anterior
    st.markdown("")
    
    # Define os cabeçalhos da requisição
    headers = {'Accept': 'application/json', 'Content-Type': 'application/json'}

    # Faz a requisição POST à API
    response = requests.request("POST", 
                                desafio_env_var.url_api, 
                                headers = headers, 
                                data = json.dumps({"query": question}))
   
    # Substituir caracteres de nova linha por <br> para exibir corretamente no Streamlit
    texto = response.text.replace('"', '').replace('\\n', '\n').replace("\n", "<br>")

    # Exibe a resposta da pergunta usando markdown
    st.markdown(formatar_texto(texto), unsafe_allow_html = True)
    