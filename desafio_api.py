# Importa o módulo os
import os

# Importa o módulo desafio_env_var com a API para o LLM
import desafio_env_var

# Importa a classe FastAPI do módulo fastapi para criar a API
from fastapi import FastAPI

# Importa a classe QdrantClient do módulo qdrant_client para conectar no banco de dados vetorial
from qdrant_client import QdrantClient    

# Importa a classe Qdrant do módulo langchain_qdrant para instanciar o banco de dados vetorial
from langchain_qdrant import Qdrant

# Importa a classe BaseModel do módulo pydantic para validar os dados que forem enviados para a API
from pydantic import BaseModel

# Importa a classe HuggingFaceEmbeddings do módulo langchain_huggingface para gerar as embeddings
from langchain_huggingface import HuggingFaceEmbeddings

# Importa a classe SentenceTransformer do módulo sentence_transformers para importar os tranformadores (vetoriais)
from sentence_transformers import SentenceTransformer

# Filtra warnings
import warnings
warnings.filterwarnings('ignore')

# -----------------------------------
# Configurações do LLM e embeddings
# -----------------------------------
class Item(BaseModel):
    query: str    

# Define o formador de sentença
model = SentenceTransformer(desafio_env_var.model_name)

# Cria uma instância de HuggingFaceEmbeddings
embeddings = HuggingFaceEmbeddings(model_name = desafio_env_var.model_name)

# Define a variável use_nvidia_api como False
use_nvidia_api = False

# Verifica se a chave da Nvidia está disponível
if desafio_env_var.nvidia_key != "":
    # Importa a classe OpenAI do módulo openai
    from openai import OpenAI
    
    # Cria uma instância OpenAI com a URL base e a chave da API
    clientOpenAi = OpenAI(base_url = desafio_env_var.baseNvidia_url, 
                          api_key = desafio_env_var.nvidia_key)

    # Define use_nvidia_api como verdadeiro
    use_nvidia_api = True

else:
    # Imprime uma mensagem indicando que não é possível usar um LLM
    print("Não é possível acessar o LLM - ApiKey inválida .")

# ---------------------------------------------------
# Conexão Qdrant (vetorial)
# ---------------------------------------------------
client = QdrantClient(url = desafio_env_var.qdrantUrl)

# Define o nome da coleção
collection_name = "DesafioICTItauDB"

# Cria uma instância de Qdrant para a consulta dos dados do banco vetorial
#
# Modelo de Armazenamento do Qdrant
# {
#   "id": 1,
#   "vector": [0.123, 0.532, 0.998, ...],
#   "payload": 
#	{
#		"page_content": "Texto original do documento",
#		"source": "arquivo.pdf"
#	}
# }       
#
qdrant = Qdrant(client = client, 
                collection_name = collection_name, 
                embeddings = embeddings)

# Cria uma instância do FastAPI
api = FastAPI()

# Define a rota /desafio_api (POST)
@api.post("/desafio_api")
async def desafio_api(item: Item):
    # Obtém a query a partir do item
    query = item.query       

    # Gerar embedding (Tranformar a pergunta do usuário em um vetor de valores numéricos para realizar a busca no banco vetorial)
    query_vector = model.encode(query).tolist()

    # Definir os parâmetros de pesquisa (E retornar até 10 resultados próximos - com os maiores scores de proximidade com o tema pesquisado)
    search_result = client.query_points(collection_name = collection_name,
                                        query = query_vector,
                                        limit = desafio_env_var.numberOfAnswers)    
        
    # Constrói o contexto e a lista de resultados -  res.payload (Dados salvos) e res.score (Valor da similaridade)
    context_vectorDb = "\n".join([res.payload.get("page_content", "") for res in search_result.points])

    # --- Concatena contextos ---
    full_context = f"VectorDB Results:\n{context_vectorDb}"

    # Define as regras do prompt que será passado ao LLM
    rolemsg = {"role": "system", "content": desafio_env_var.promptDefault}
    
    # Define as mensagens (contexto) passado ao LLM
    messages = [rolemsg, {"role": "user", "content": f"{full_context}\n\nQuestion: {query}"}]

    # Verifica se a API da Nvidia está sendo usada
    if use_nvidia_api:
            # Faz a chamada do LLM usando a API da Nvidia (LLM hospedado e suportado pelo site da NVidia)
        resposta = clientOpenAi.chat.completions.create(model = desafio_env_var. model_nameLLM,    # Modelo de LLM utilizado
                                                        messages = messages,                        # Menssagens passada ao LLM (Contexto)
                                                        temperature = desafio_env_var.temperature, # Quanto mais próximo de 0 mais exata é a resposta
                                                        top_p = desafio_env_var.top_p,             # Retorno apenas a 1a resposta
                                                        max_tokens = desafio_env_var.max_tokens,   # Limita a resposta ao tamanho de 8000 tokens (A resposta deve ser objetiva e clara) 
                                                        stream = False)
    
        # Obtém a resposta do LLM (Texto gerado pelo LLM)
        response = resposta.choices[0].message.content

    else:
        # Imprime uma mensagem indicando que não é possível usar um LLM
        print("Não é possível chamar o LLM - chamador via API.")
    
    #definir o retorno
    return response 

# Chamada do Main
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(api, host = "0.0.0.0", port = 8000)