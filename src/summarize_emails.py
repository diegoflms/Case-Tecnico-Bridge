# Neste módulo, o requisito 3.3 é implementado, utilizando a API do OpenAI para resumir o conteúdo dos emails dos gerentes.
# No EMAIL_SUMMARY_SCHEMA, definimos a estrutura esperada para o resumo, incluindo o resumo geral, destaques, alertas e sentimento geral.
# A função summarize_manager_email é responsável por enviar o conteúdo do email para a API do OpenAI e retornar o resumo estruturado conforme o schema definido. O modelo utilizado é o "gpt-4.1-mini" para garantir respostas rápidas e precisas, mantendo a temperatura em 0 para evitar variações no output.
# As técnicas de engenharia de prompt aplicadas (role prompting, constraint-based prompting e output formatting) garantem que a resposta seja relevante, focada e estruturada de acordo com as necessidades do caso.

import json
import os
from typing import Any
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

EMAIL_SUMMARY_SCHEMA = {
    "type": "object",
    "properties": {
        "resumo": {
            "type": "string",
        },
        "destaques": {
            "type": "array",
            "items": {"type": "string"},
            "maxItems": 3,
        },
        "alertas": {
            "type": "array",
            "items": {"type": "string"},
        },
        "sentimento_geral": {
            "type": "string",
            "enum": ["positivo", "neutro", "negativo"],
        },
    },
    "required": ["resumo", "destaques", "alertas", "sentimento_geral"],
    "additionalProperties": False,
}

def summarize_manager_email(email_text: str) -> dict[str, Any]:
    """
    Summarize a manager email using the OpenAI API.
    """
    response = client.responses.create(
        model="gpt-4.1-mini",
        input=[
            {
                "role": "system",
                "content": (
                    "Você é um Analista de Operações sênior especializado em postos de combustíveis. "
                    "Sua tarefa é extrair inteligência de relatórios mensais de gerentes de filiais. "
                    "REGRAS CRÍTICAS:\n"
                    "1. Baseie-se exclusivamente no texto fornecido.\n"
                    "2. O 'resumo' deve ter exatamente entre 2 e 3 frases.\n"
                    "3. 'alertas' devem focar em riscos operacionais, financeiros ou de segurança.\n"
                ),
            },
            {
                "role": "user",
                "content": email_text,
            },
        ],
        text={
            "format": {
                "type": "json_schema",
                "name": "manager_email_summary",
                "schema": EMAIL_SUMMARY_SCHEMA,
                "strict": True,
            }
        },
        temperature=0,
    )

    raw_output = response.output_text.strip()

    summary = json.loads(raw_output)

    return summary