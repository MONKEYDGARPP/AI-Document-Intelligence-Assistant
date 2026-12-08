
import requests

OLLAMA_URL = "http://localhost:11434/api/chat"
MODEL_NAME = "llama3.2:1b"


def generate_response(prompt):

    
    
    payload = {
        "model": MODEL_NAME,
        "messages": [
            {
                "role": "system",
                "content": (
                    "You are a document question-answering assistant. "
                    "Read the supplied document carefully. "
                    "If the answer is explicitly present, answer using "
                    "that information. Never claim information is missing "
                    "when it is present. Never invent facts. "
                    "If the answer is absent, say the document does not "
                    "contain this information. Keep answers short."
                )
            },
            {
                "role": "user",
                "content": prompt
            }
        ],
        "stream": False,
        "options": {
            "temperature": 0,
            "num_predict": 100
        }
    }



    try:

        response = requests.post(
            OLLAMA_URL,
            json=payload,
            timeout=180
        )

        response.raise_for_status()

        result = response.json()

        answer = result["message"]["content"]

        return answer

    except requests.exceptions.ConnectionError:
        return "Error: Ollama is not running."

    except requests.exceptions.Timeout:
        return "Error: The LLM request timed out."

    except requests.exceptions.RequestException as error:
        return f"Error communicating with Ollama: {error}"
