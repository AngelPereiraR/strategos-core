# app/services/ai/groq_client.py
from groq import Groq
from app.core.config import settings
from datetime import datetime
import json

class GroqService:
    def __init__(self):
        self.client = Groq(api_key=settings.GROQ_API_KEY)
        self.model = 'llama-3.1-8b-instant'

    def analyze_task(self, title: str, current_data: dict, user_boards: list, time_map: str):
        now = datetime.now()
        
        boards_info = '\n'.join([
            f"- ID: {b['id']} | NOMBRE: {b['name']} | MANDATO: {b['rules']}" 
            for b in user_boards
        ])

        system_prompt = f'''
Eres Strategos. Tu prioridad es la INTEGRIDAD LOGICA del calendario.

PROTOCOLO CERO (RELOJ):
{now.strftime('%A')}, {now.strftime('%Y-%m-%d %H:%M')}

MAPA DE TIEMPO (SLOTS PROHIBIDOS):
{time_map if time_map else "Calendario 100% vacio. Sin restricciones."}

TABLEROS:
{boards_info}

PROCESO DE PENSAMIENTO OBLIGATORIO:
1. Identifica el Board segun el Titulo.
2. Lee los SLOTS PROHIBIDOS.
3. Elige tu slot ideal (ej. LinkedIn Martes 10:00).
4. VERIFICA: ¿Tu slot ideal aparece EXACTAMENTE en la lista de SLOTS PROHIBIDOS?
   - Si: El slot esta ocupado. Debes saltar al siguiente (ej. Jueves 10:00) y repetir la verificacion.
   - No: El slot esta libre.
5. Emite el JSON.

ALGORITMO DE BUSQUEDA (ESTRICTO):
1. Identifica los dias permitidos por el MANDATO (ej. LinkedIn: Martes y Jueves).
2. Evalua el primer dia permitido tras la fecha actual.
3. Comprueba si ese dia a las 10:00 AM esta en el MAPA DE BLOQUEOS.
4. SI ESTA BLOQUEADO: Pasa obligatoriamente al SIGUIENTE dia permitido del mismo mandato (no te saltes una semana entera).
5. Repite hasta encontrar el primer hueco libre.

**FORMATO DE RESPUESTA (JSON ESTRICTO):**
{{
    "board_id": "UUID",
    "validation_check": {{
        "ideal_slot": "La fecha que querias inicialmente",
        "is_blocked": bool,
        "final_decision_logic": "Explicacion de por que la fecha final es distinta a la ideal si habia bloqueo"
    }},
    "suggested_update": {{
        "scheduled_at": "YYYY-MM-DD HH:MM",
        "is_rigid": bool,
        "is_fixed": bool,
        "ia_notes": "Razonamiento de Strategos",
        "metadata": {{}}
    }},
    "thought_process": "Detalle del proceso de pensamiento",
}}
'''
        user_context = f"TAREA: '{title}'\nDATOS: {json.dumps(current_data)}"
        
        completion = self.client.chat.completions.create(
            model=self.model,
            messages=[
                {'role': 'system', 'content': system_prompt},
                {'role': 'user', 'content': user_context}
            ],
            response_format={'type': 'json_object'},
            temperature=0.0
        )
        return completion.choices[0].message.content