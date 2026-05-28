import os
import json
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
from dotenv import load_dotenv

load_dotenv()

PROMPT = """
Com base na transcrição abaixo de uma consulta médica, gere um prontuário
estruturado em formato JSON com exatamente estes campos:

{{
  "paciente": {{
    "nome": "extrair ou 'Não informado'",
    "idade": "extrair ou 'Não informado'",
    "sexo": "extrair ou 'Não informado'"
  }},
  "data_consulta": "extrair ou 'Não informado'",
  "medico_responsavel": "extrair ou 'Não informado'",
  "queixa_principal": "motivo da consulta",
  "historico": "descrição do histórico relatado",
  "hipotese_diagnostica": "diagnóstico levantado",
  "conduta": {{
    "medicamentos": ["lista"],
    "exames_solicitados": ["lista"],
    "orientacoes": "orientações ao paciente"
  }},
  "retorno": "prazo ou 'Não agendado'",
  "observacoes": "outros pontos relevantes"
}}

Responda SOMENTE com o JSON, sem texto adicional e sem markdown.

TRANSCRIÇÃO:
{transcricao}
"""

def gerar_prontuario(transcricao: str) -> dict:
    chat = ChatGroq(
        model="llama-3.3-70b-versatile",
        api_key=os.getenv("GROQ_API_KEY"),
        temperature=0.1
    )

    template = ChatPromptTemplate.from_messages([
        ("system", "Você é um assistente médico especializado em documentação clínica."),
        ("user", PROMPT)
    ])

    chain = template | chat
    resposta = chain.invoke({"transcricao": transcricao}).content
    resposta_limpa = resposta.strip().replace("```json", "").replace("```", "")
    return json.loads(resposta_limpa)