# main.py - VERSIÓN COMPLETA RESTAURADA

import os
import logging
import sqlite3
from dotenv import load_dotenv
from datetime import date, datetime, timedelta
from typing import List, Dict, Any, Optional
from ast import literal_eval
import re

import uvicorn
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from fastapi.middleware.cors import CORSMiddleware

# Configurar logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# ===============================================
# PROCESADOR DE FECHAS NATURALES
# ===============================================

class ProcesadorFechasNaturales:
    def __init__(self):
        self.fecha_referencia = date.today()
        
        self.dias_semana = {
            'lunes': 0, 'martes': 1, 'miércoles': 2, 'miercoles': 2,
            'jueves': 3, 'viernes': 4, 'sábado': 5, 'sabado': 5, 'domingo': 6
        }
        
        self.meses = {
            'enero': 1, 'febrero': 2, 'marzo': 3, 'abril': 4,
            'mayo': 5, 'junio': 6, 'julio': 7, 'agosto': 8,
            'septiembre': 9, 'setiembre': 9, 'octubre': 10, 
            'noviembre': 11, 'diciembre': 12
        }
        
        self.numeros_texto = {
            'uno': 1, 'una': 1, 'dos': 2, 'tres': 3, 'cuatro': 4, 'cinco': 5,
            'seis': 6, 'siete': 7, 'ocho': 8, 'nueve': 9, 'diez': 10,
            'once': 11, 'doce': 12, 'trece': 13, 'catorce': 14, 'quince': 15,
            'veinte': 20, 'veintiuno': 21, 'treinta': 30
        }
    
    def limpiar_texto(self, texto: str) -> str:
        texto = texto.lower().strip()
        palabras_ignorar = ['el', 'la', 'los', 'las', 'de', 'del', 'al', 'en', 'por', 'para']
        palabras = texto.split()
        palabras_filtradas = [p for p in palabras if p not in palabras_ignorar]
        return ' '.join(palabras_filtradas)
    
    def extraer_numero(self, texto: str) -> Optional[int]:
        numeros = re.findall(r'\b\d+\b', texto)
        if numeros:
            return int(numeros[0])
        
        for palabra, numero in self.numeros_texto.items():
            if palabra in texto:
                return numero
        
        return None
    
    def procesar_fecha_individual(self, texto: str) -> Optional[date]:
        try:
            return datetime.strptime(texto, '%Y-%m-%d').date()
        except:
            pass
        
        texto_limpio = self.limpiar_texto(texto)
        
        if 'hoy' in texto_limpio:
            return self.fecha_referencia
        
        if 'mañana' in texto_limpio:
            return self.fecha_referencia + timedelta(days=1)
        
        # Buscar días de la semana
        for dia, num_dia in self.dias_semana.items():
            if dia in texto_limpio:
                dias_hasta = (num_dia - self.fecha_referencia.weekday()) % 7
                if dias_hasta == 0:
                    dias_hasta = 7  # Próximo día de la semana
                return self.fecha_referencia + timedelta(days=dias_hasta)
        
        # Buscar fechas relativas
        if 'próximo' in texto_limpio or 'proximo' in texto_limpio:
            for mes, num_mes in self.meses.items():
                if mes in texto_limpio:
                    año = self.fecha_referencia.year
                    if num_mes <= self.fecha_referencia.month:
                        año += 1
                    try:
                        return date(año, num_mes, 1)
                    except:
                        pass
        
        return None
    
    def procesar_duracion(self, texto: str) -> Optional[int]:
        texto_limpio = self.limpiar_texto(texto)
        
        if 'noches' in texto_limpio or 'noche' in texto_limpio:
            numero = self.extraer_numero(texto_limpio)
            if numero:
                return numero
        
        if 'días' in texto_limpio or 'dias' in texto_limpio or 'día' in texto_limpio or 'dia' in texto_limpio:
            numero = self.extraer_numero(texto_limpio)
            if numero:
                return numero
        
        if 'semana' in texto_limpio:
            numero = self.extraer_numero(texto_limpio)
            if numero:
                return numero * 7
            elif 'una' in texto_limpio:
                return 7
        
        return None
    
    def procesar_fechas_naturales(self, texto: str) -> Dict[str, Any]:
        """Procesa un texto con fechas naturales y devuelve fechas estructuradas"""
        resultado = {
            'fecha_inicio': None,
            'fecha_fin': None,
            'duracion_noches': None,
            'texto_procesado': texto
        }
        
        texto_limpio = self.limpiar_texto(texto)
        
        # Buscar fecha de inicio
        fecha_inicio = self.procesar_fecha_individual(texto_limpio)
        if fecha_inicio:
            resultado['fecha_inicio'] = fecha_inicio.strftime('%Y-%m-%d')
        
        # Buscar duración
        duracion = self.procesar_duracion(texto_limpio)
        if duracion:
            resultado['duracion_noches'] = duracion
            if fecha_inicio:
                fecha_fin = fecha_inicio + timedelta(days=duracion)
                resultado['fecha_fin'] = fecha_fin.strftime('%Y-%m-%d')
        
        return resultado

# ===============================================
# CONFIGURACIÓN INICIAL
# ===============================================

load_dotenv()

# Inicializar procesador de fechas
procesador_fechas = ProcesadorFechasNaturales()

# Check if OpenAI API key is configured
openai_api_key = os.getenv("OPENAI_API_KEY")
LANGCHAIN_AVAILABLE = False

if openai_api_key is None or openai_api_key == "your-openai-api-key-here" or openai_api_key == "":
    print("⚠️ AVISO: La variable de entorno OPENAI_API_KEY no está configurada correctamente.")
    print("El servidor funcionará en modo básico sin chatbot inteligente.")
    llm = None
else:
    try:
        # Import LangChain components
        from langchain_openai import ChatOpenAI, OpenAIEmbeddings
        from langchain.agents import AgentExecutor, create_openai_tools_agent, Tool
        from langchain.tools import StructuredTool
        from langchain_community.vectorstores import FAISS
        from langchain.chains import create_retrieval_chain
        from langchain.chains.combine_documents import create_stuff_documents_chain
        from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
        from langchain_core.documents import Document
        from langchain_core.messages import HumanMessage, AIMessage
        
        llm = ChatOpenAI(model="gpt-4-turbo", temperature=0)
        embeddings = OpenAIEmbeddings()
        LANGCHAIN_AVAILABLE = True
        print("✅ LangChain y OpenAI configurados correctamente")
    except Exception as e:
        print(f"❌ Error configurando LangChain: {e}")
        llm = None

# FastAPI app
app = FastAPI(title="API del Chatbot del Camping La Rosaleda", version="2.0")

# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
    allow_headers=["*"],
)

# Database connection
try:
    conn = sqlite3.connect('rosaleda_camping_new.db')
    cursor = conn.cursor()
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
    tables = cursor.fetchall()
    conn.close()
    print(f"✅ Base de datos conectada: rosaleda_camping_new.db ({len(tables)} tablas)")
    db_connection = True
except Exception as e:
    print(f"❌ Error conectando base de datos: {e}")
    db_connection = False

# ===============================================
# FUNCIONES DE BASE DE DATOS AVANZADAS
# ===============================================

def obtener_alojamientos_disponibles(fecha_inicio: str = None, fecha_fin: str = None) -> List[Dict]:
    """Obtiene alojamientos disponibles con información detallada"""
    try:
        conn = sqlite3.connect('rosaleda_camping_new.db')
        cursor = conn.cursor()
        
        query = """
            SELECT id, nombre, descripcion, capacidad_maxima, tipo_categoria, numeros_disponibles
            FROM alojamientos 
            ORDER BY tipo_categoria, capacidad_maxima
        """
        
        cursor.execute(query)
        alojamientos = cursor.fetchall()
        conn.close()
        
        resultado = []
        for aloj in alojamientos:
            resultado.append({
                'id': aloj[0],
                'nombre': aloj[1],
                'descripcion': aloj[2],
                'capacidad': aloj[3],
                'tipo': aloj[4],
                'numeros_disponibles': aloj[5]
            })
        
        return resultado
        
    except Exception as e:
        logger.error(f"Error obteniendo alojamientos: {e}")
        return []

def obtener_precios_alojamiento(alojamiento_id: int, fecha_inicio: str = None) -> Dict:
    """Obtiene precios detallados de un alojamiento"""
    try:
        conn = sqlite3.connect('rosaleda_camping_new.db')
        cursor = conn.cursor()
        
        # Obtener información del alojamiento
        cursor.execute("SELECT nombre, tipo_categoria FROM alojamientos WHERE id = ?", (alojamiento_id,))
        aloj_info = cursor.fetchone()
        
        if not aloj_info:
            conn.close()
            return {'error': 'Alojamiento no encontrado'}
        
        nombre, tipo = aloj_info
        resultado = {
            'nombre': nombre,
            'tipo': tipo,
            'precios': []
        }
        
        # Obtener precios según el tipo
        if tipo == "parcela":
            cursor.execute("""
                SELECT periodo, precio_noche, fecha_inicio, fecha_fin, duracion_estancia
                FROM precios_temporadas 
                WHERE alojamiento_id = ? AND activo = 1
                ORDER BY fecha_inicio
            """, (alojamiento_id,))
            
            precios = cursor.fetchall()
            for precio in precios:
                resultado['precios'].append({
                    'periodo': precio[0],
                    'precio_noche': float(precio[1]),
                    'fecha_inicio': precio[2],
                    'fecha_fin': precio[3],
                    'duracion_estancia': precio[4]
                })
                
        elif tipo == "tiny":
            cursor.execute("""
                SELECT periodo, precio_noche, fecha_inicio, fecha_fin, duracion_estancia
                FROM precios_tinys 
                WHERE activo = 1
                ORDER BY fecha_inicio
            """)
            
            precios = cursor.fetchall()
            for precio in precios:
                resultado['precios'].append({
                    'periodo': precio[0],
                    'precio_noche': float(precio[1]),
                    'fecha_inicio': precio[2],
                    'fecha_fin': precio[3],
                    'duracion_estancia': precio[4]
                })
        
        conn.close()
        return resultado
        
    except Exception as e:
        logger.error(f"Error obteniendo precios: {e}")
        return {'error': str(e)}

def verificar_disponibilidad(alojamiento_id: int, fecha_inicio: str, fecha_fin: str) -> Dict:
    """Verifica disponibilidad de un alojamiento en fechas específicas"""
    try:
        conn = sqlite3.connect('rosaleda_camping_new.db')
        cursor = conn.cursor()
        
        # Verificar reservas existentes
        cursor.execute("""
            SELECT COUNT(*) FROM reservas 
            WHERE alojamiento_id = ? 
            AND ((fecha_inicio <= ? AND fecha_fin > ?) OR 
                 (fecha_inicio < ? AND fecha_fin >= ?) OR
                 (fecha_inicio >= ? AND fecha_fin <= ?))
            AND estado NOT IN ('cancelada', 'rechazada')
        """, (alojamiento_id, fecha_inicio, fecha_inicio, fecha_fin, fecha_fin, fecha_inicio, fecha_fin))
        
        reservas_conflicto = cursor.fetchone()[0]
        conn.close()
        
        return {
            'disponible': reservas_conflicto == 0,
            'reservas_conflicto': reservas_conflicto
        }
        
    except Exception as e:
        logger.error(f"Error verificando disponibilidad: {e}")
        return {'disponible': False, 'error': str(e)}

def crear_reserva_db(datos_reserva: Dict) -> Dict:
    """Crea una nueva reserva en la base de datos"""
    try:
        conn = sqlite3.connect('rosaleda_camping_new.db')
        cursor = conn.cursor()
        
        # Insertar reserva
        cursor.execute("""
            INSERT INTO reservas (
                alojamiento_id, nombre_cliente, email_cliente, telefono_cliente,
                fecha_inicio, fecha_fin, num_adultos, num_ninos, 
                precio_total, estado, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, 'pendiente', datetime('now'))
        """, (
            datos_reserva.get('alojamiento_id'),
            datos_reserva.get('nombre_cliente'),
            datos_reserva.get('email_cliente'),
            datos_reserva.get('telefono_cliente'),
            datos_reserva.get('fecha_inicio'),
            datos_reserva.get('fecha_fin'),
            datos_reserva.get('num_adultos', 1),
            datos_reserva.get('num_ninos', 0),
            datos_reserva.get('precio_total', 0),
        ))
        
        reserva_id = cursor.lastrowid
        conn.commit()
        conn.close()
        
        return {
            'success': True,
            'reserva_id': reserva_id,
            'mensaje': 'Reserva creada exitosamente'
        }
        
    except Exception as e:
        logger.error(f"Error creando reserva: {e}")
        return {'success': False, 'error': str(e)}

# ===============================================
# HERRAMIENTAS PARA LANGCHAIN
# ===============================================

def herramienta_buscar_alojamientos(query: str = "") -> str:
    """Busca y muestra alojamientos disponibles"""
    try:
        alojamientos = obtener_alojamientos_disponibles()
        
        if not alojamientos:
            return "❌ No se pudieron obtener los alojamientos en este momento."
        
        respuesta = "🏕️ **ALOJAMIENTOS DISPONIBLES - CAMPING LA ROSALEDA**\n\n"
        
        # Agrupar por tipo
        tipos = {}
        for aloj in alojamientos:
            tipo = aloj['tipo']
            if tipo not in tipos:
                tipos[tipo] = []
            tipos[tipo].append(aloj)
        
        # Mostrar por categorías
        for tipo, lista_aloj in tipos.items():
            if tipo == "bungalow":
                respuesta += "🏠 **BUNGALOWS** (No se permiten mascotas)\n\n"
            elif tipo == "parcela":
                respuesta += "🏕️ **PARCELAS** (Mascotas permitidas sep-jun €1/noche)\n\n"
            elif tipo == "tiny":
                respuesta += "🏘️ **TINY HOUSE**\n\n"
            
            for aloj in lista_aloj:
                respuesta += f"**🌟 {aloj['nombre']}** - Capacidad: {aloj['capacidad']} personas\n"
                respuesta += f"• {aloj['descripcion'][:150]}...\n\n"
        
        respuesta += "✨ **Para consultar precios específicos, dime el alojamiento que te interesa.**"
        return respuesta
        
    except Exception as e:
        return f"❌ Error buscando alojamientos: {e}"

def herramienta_consultar_precios(nombre_alojamiento: str) -> str:
    """Consulta precios de un alojamiento específico"""
    try:
        conn = sqlite3.connect('rosaleda_camping_new.db')
        cursor = conn.cursor()
        
        # Buscar alojamiento
        cursor.execute("SELECT id, nombre, tipo_categoria FROM alojamientos WHERE nombre LIKE ?", 
                      (f"%{nombre_alojamiento}%",))
        aloj_data = cursor.fetchone()
        
        if not aloj_data:
            conn.close()
            return f"❌ No se encontró el alojamiento '{nombre_alojamiento}'"
        
        aloj_id, nombre, tipo = aloj_data
        precios_info = obtener_precios_alojamiento(aloj_id)
        
        respuesta = f"💰 **Precios para {nombre}**\n\n"
        
        if 'error' in precios_info:
            respuesta += f"❌ {precios_info['error']}"
        elif precios_info['precios']:
            for precio in precios_info['precios']:
                respuesta += f"• {precio['periodo']}: €{precio['precio_noche']:.2f}/noche\n"
                respuesta += f"  Vigente: {precio['fecha_inicio']} al {precio['fecha_fin']}\n\n"
        else:
            respuesta += "• Precios disponibles bajo consulta\n"
        
        respuesta += "\n📞 Para reservas y más información, contáctanos."
        return respuesta
        
    except Exception as e:
        return f"❌ Error consultando precios: {e}"

def herramienta_verificar_disponibilidad(nombre_alojamiento: str, fecha_inicio: str, fecha_fin: str) -> str:
    """Verifica disponibilidad de un alojamiento"""
    try:
        conn = sqlite3.connect('rosaleda_camping_new.db')
        cursor = conn.cursor()
        
        cursor.execute("SELECT id, nombre FROM alojamientos WHERE nombre LIKE ?", 
                      (f"%{nombre_alojamiento}%",))
        aloj_data = cursor.fetchone()
        
        if not aloj_data:
            conn.close()
            return f"❌ No se encontró el alojamiento '{nombre_alojamiento}'"
        
        aloj_id, nombre = aloj_data
        disponibilidad = verificar_disponibilidad(aloj_id, fecha_inicio, fecha_fin)
        
        if 'error' in disponibilidad:
            return f"❌ Error verificando disponibilidad: {disponibilidad['error']}"
        
        if disponibilidad['disponible']:
            return f"✅ **{nombre}** está DISPONIBLE del {fecha_inicio} al {fecha_fin}"
        else:
            return f"❌ **{nombre}** NO está disponible del {fecha_inicio} al {fecha_fin} (hay {disponibilidad['reservas_conflicto']} reservas en conflicto)"
        
    except Exception as e:
        return f"❌ Error verificando disponibilidad: {e}"

def herramienta_procesar_fechas(texto_fechas: str) -> str:
    """Procesa texto con fechas naturales"""
    try:
        resultado = procesador_fechas.procesar_fechas_naturales(texto_fechas)
        
        respuesta = "📅 **Fechas procesadas:**\n\n"
        
        if resultado['fecha_inicio']:
            respuesta += f"• Fecha de inicio: {resultado['fecha_inicio']}\n"
        
        if resultado['fecha_fin']:
            respuesta += f"• Fecha de fin: {resultado['fecha_fin']}\n"
        
        if resultado['duracion_noches']:
            respuesta += f"• Duración: {resultado['duracion_noches']} noches\n"
        
        if not any([resultado['fecha_inicio'], resultado['fecha_fin'], resultado['duracion_noches']]):
            respuesta += "❌ No se pudieron interpretar las fechas del texto.\n"
            respuesta += "Por favor, usa formatos como:\n"
            respuesta += "- 'del 15 de julio al 20 de julio'\n"
            respuesta += "- 'mañana por 5 noches'\n"
            respuesta += "- '2024-07-15 al 2024-07-20'"
        
        return respuesta
        
    except Exception as e:
        return f"❌ Error procesando fechas: {e}"

# ===============================================
# CONFIGURACIÓN DE LANGCHAIN COMPLETA
# ===============================================

agent_executor = None

if LANGCHAIN_AVAILABLE and llm is not None:
    try:
        # Crear herramientas avanzadas
        herramientas = [
            Tool.from_function(
                func=herramienta_buscar_alojamientos,
                name="BuscarAlojamientos",
                description="Busca y muestra todos los alojamientos disponibles del camping"
            ),
            Tool.from_function(
                func=herramienta_consultar_precios,
                name="ConsultarPrecios",
                description="Consulta precios específicos de un alojamiento. Parámetro: nombre del alojamiento"
            ),
            Tool.from_function(
                func=herramienta_verificar_disponibilidad,
                name="VerificarDisponibilidad", 
                description="Verifica si un alojamiento está disponible en fechas específicas. Parámetros: nombre_alojamiento, fecha_inicio (YYYY-MM-DD), fecha_fin (YYYY-MM-DD)"
            ),
            Tool.from_function(
                func=herramienta_procesar_fechas,
                name="ProcesarFechas",
                description="Procesa texto con fechas naturales y las convierte a formato estructurado. Parámetro: texto con fechas"
            )
        ]
        
        # Crear documentos para RAG
        docs_camping = [
            Document(page_content="""
            Camping La Rosaleda es un camping familiar ubicado en un entorno natural privilegiado.
            Ofrecemos diferentes tipos de alojamiento: bungalows, parcelas y tiny houses.
            
            POLÍTICAS IMPORTANTES:
            - Mascotas: Permitidas en parcelas de septiembre a junio (€1/noche). Prohibidas en julio y agosto.
            - No se permiten mascotas en bungalows ni tiny houses.
            - Check-in: 16:00 - Check-out: 12:00
            - Depósito de seguridad requerido para bungalows
            
            SERVICIOS INCLUIDOS:
            - Piscina, restaurante, supermercado
            - WiFi gratuito, parking
            - Zona de juegos infantiles
            - Lavandería
            """, metadata={"tipo": "info_general"}),
            
            Document(page_content="""
            PROCESO DE RESERVA:
            1. Seleccionar alojamiento y fechas
            2. Verificar disponibilidad
            3. Proporcionar datos del cliente (nombre, email, teléfono)
            4. Confirmar precios y condiciones
            5. Realizar depósito o pago
            
            DATOS OBLIGATORIOS PARA RESERVA:
            - Nombre completo del titular
            - Email de contacto
            - Teléfono de contacto
            - Número de adultos y niños
            - Fechas exactas de estancia
            """, metadata={"tipo": "proceso_reserva"})
        ]
        
        # Crear vectorstore
        vectorstore = FAISS.from_documents(docs_camping, embeddings)
        retriever = vectorstore.as_retriever(search_kwargs={"k": 2})
        
        # Crear prompt del agente con RAG
        agent_prompt = ChatPromptTemplate.from_messages([
            ("system", """
            Eres el asistente virtual oficial del Camping La Rosaleda. Tu nombre es "Rosaleda Assistant".
            
            CONTEXTO ACTUAL:
            - Fecha de hoy: {today}
            - Tienes acceso a información actualizada sobre alojamientos, precios y disponibilidad
            - Siempre responde en español de forma profesional y amigable
            
            HERRAMIENTAS DISPONIBLES:
            - BuscarAlojamientos: Muestra todos los alojamientos disponibles
            - ConsultarPrecios: Obtiene precios específicos de un alojamiento
            - VerificarDisponibilidad: Verifica disponibilidad en fechas específicas
            - ProcesarFechas: Convierte fechas naturales a formato estructurado
            
            PROTOCOLO DE RESERVAS:
            1. Cuando alguien quiere reservar, SIEMPRE usa BuscarAlojamientos primero
            2. Ayuda a elegir el alojamiento más adecuado según sus necesidades
            3. Usa ConsultarPrecios para mostrar tarifas exactas
            4. Si mencionan fechas, usa ProcesarFechas para interpretarlas
            5. Verifica disponibilidad con VerificarDisponibilidad
            6. Para confirmar reserva, solicita OBLIGATORIAMENTE:
               - Nombre completo
               - Email
               - Teléfono
               - Número exacto de adultos y niños
               - Fechas confirmadas
            
            INFORMACIÓN ADICIONAL:
            {context}
            
            Sé proactivo, pregunta por las necesidades específicas del cliente y ofrece alternativas.
            """),
            MessagesPlaceholder(variable_name="chat_history"),
            ("human", "{input}"),
            ("placeholder", "{agent_scratchpad}"),
        ])
        
        # Crear cadena de documentos
        document_chain = create_stuff_documents_chain(llm, agent_prompt)
        
        # Crear agente
        agent = create_openai_tools_agent(llm, herramientas, agent_prompt)
        agent_executor = AgentExecutor(
            agent=agent, 
            tools=herramientas, 
            verbose=True,
            max_iterations=5,
            return_intermediate_steps=True
        )
        
        print("✅ Agente inteligente con RAG configurado correctamente")
        
    except Exception as e:
        print(f"❌ Error configurando agente avanzado: {e}")
        agent_executor = None

# ===============================================
# MODELOS PYDANTIC
# ===============================================

class UserInput(BaseModel):
    pregunta: str
    historial: List[Dict[str, Any]] = []

class ReservationInput(BaseModel):
    nombre_alojamiento: str
    nombre_cliente: str
    email_cliente: str
    telefono_cliente: str
    fecha_inicio: str
    fecha_fin: str
    num_adultos: int = 1
    num_ninos: int = 0
    comentarios: Optional[str] = None

class DateProcessingInput(BaseModel):
    texto_fechas: str

# ===============================================
# RUTAS DE LA API
# ===============================================

@app.get("/")
def read_root():
    """Endpoint de información del servidor"""
    return {
        "mensaje": "🏕️ API del Chatbot del Camping La Rosaleda",
        "version": "2.0",
        "estado": "Funcionando correctamente",
        "chatbot_inteligente": LANGCHAIN_AVAILABLE,
        "base_datos": db_connection,
        "funcionalidades": [
            "Chat inteligente con IA",
            "Consulta de alojamientos",
            "Verificación de precios",
            "Comprobación de disponibilidad",
            "Procesamiento de fechas naturales",
            "Sistema completo de reservas"
        ]
    }

@app.post("/chat")
async def chat_with_agent(user_input: UserInput):
    """Endpoint principal de chat con el agente inteligente"""
    if agent_executor is not None:
        try:
            # Preparar contexto
            today_date = date.today().strftime("%Y-%m-%d")
            chat_history = []
            
            # Procesar historial
            for msg in user_input.historial:
                if msg.get('sender') == 'user':
                    chat_history.append(HumanMessage(content=msg['text']))
                else:
                    chat_history.append(AIMessage(content=msg['text']))
            
            # Obtener contexto de documentos
            context_docs = retriever.get_relevant_documents(user_input.pregunta)
            context = "\n".join([doc.page_content for doc in context_docs])
            
            # Ejecutar agente
            response = await agent_executor.ainvoke({
                "input": user_input.pregunta,
                "today": today_date,
                "context": context,
                "chat_history": chat_history
            })
            
            return {
                "respuesta": response.get("output", "No se obtuvo respuesta."),
                "pasos_intermedios": [step[0].tool for step in response.get("intermediate_steps", [])],
                "modo": "agente_inteligente"
            }
            
        except Exception as e:
            logger.error(f"Error en chat inteligente: {e}")
            return {
                "respuesta": f"❌ Error procesando con agente inteligente: {str(e)}",
                "pasos_intermedios": [],
                "modo": "error"
            }
    else:
        # Modo básico mejorado
        pregunta_lower = user_input.pregunta.lower()
        
        if any(word in pregunta_lower for word in ["reservar", "reserva", "booking", "book", "alojamiento", "alojamientos"]):
            respuesta = herramienta_buscar_alojamientos()
        elif "precio" in pregunta_lower:
            respuesta = "💰 Para consultar precios específicos, dime el tipo de alojamiento que te interesa."
        elif "disponibilidad" in pregunta_lower:
            respuesta = "📅 Para verificar disponibilidad, necesito el alojamiento y las fechas específicas."
        elif "fecha" in pregunta_lower:
            respuesta = herramienta_procesar_fechas(user_input.pregunta)
        else:
            respuesta = """¡Hola! Soy el asistente del Camping La Rosaleda 🏕️

Te ayudo con:
• 🏠 Consultar alojamientos disponibles
• 💰 Verificar precios y tarifas
• 📅 Comprobar disponibilidad
• 📝 Realizar reservas
• ℹ️ Información general del camping

¿En qué puedo ayudarte hoy?"""
        
        return {
            "respuesta": respuesta,
            "pasos_intermedios": ["Procesado en modo básico"],
            "modo": "basico"
        }

@app.get("/alojamientos")
def get_accommodations():
    """Obtiene lista completa de alojamientos"""
    alojamientos = obtener_alojamientos_disponibles()
    return {
        "alojamientos": alojamientos,
        "total": len(alojamientos)
    }

@app.get("/alojamientos/{alojamiento_id}/precios")
def get_accommodation_prices(alojamiento_id: int):
    """Obtiene precios de un alojamiento específico"""
    precios = obtener_precios_alojamiento(alojamiento_id)
    return precios

@app.post("/disponibilidad")
def check_availability(alojamiento_id: int, fecha_inicio: str, fecha_fin: str):
    """Verifica disponibilidad de un alojamiento"""
    disponibilidad = verificar_disponibilidad(alojamiento_id, fecha_inicio, fecha_fin)
    return disponibilidad

@app.post("/reserva")
def crear_reserva(reserva: ReservationInput):
    """Crea una nueva reserva"""
    try:
        # Validar datos obligatorios
        if not all([reserva.nombre_cliente, reserva.email_cliente, reserva.telefono_cliente]):
            raise HTTPException(status_code=400, detail="Nombre, email y teléfono son obligatorios")
        
        # Buscar alojamiento
        conn = sqlite3.connect('rosaleda_camping_new.db')
        cursor = conn.cursor()
        cursor.execute("SELECT id FROM alojamientos WHERE nombre LIKE ?", (f"%{reserva.nombre_alojamiento}%",))
        aloj_data = cursor.fetchone()
        conn.close()
        
        if not aloj_data:
            raise HTTPException(status_code=404, detail="Alojamiento no encontrado")
        
        alojamiento_id = aloj_data[0]
        
        # Verificar disponibilidad
        disponibilidad = verificar_disponibilidad(alojamiento_id, reserva.fecha_inicio, reserva.fecha_fin)
        if not disponibilidad['disponible']:
            raise HTTPException(status_code=409, detail="El alojamiento no está disponible en las fechas solicitadas")
        
        # Crear reserva
        datos_reserva = {
            'alojamiento_id': alojamiento_id,
            'nombre_cliente': reserva.nombre_cliente,
            'email_cliente': reserva.email_cliente,
            'telefono_cliente': reserva.telefono_cliente,
            'fecha_inicio': reserva.fecha_inicio,
            'fecha_fin': reserva.fecha_fin,
            'num_adultos': reserva.num_adultos,
            'num_ninos': reserva.num_ninos,
            'precio_total': 0  # Calcular según tarifas
        }
        
        resultado = crear_reserva_db(datos_reserva)
        
        if resultado['success']:
            return {
                "mensaje": "✅ Reserva creada exitosamente",
                "reserva_id": resultado['reserva_id'],
                "detalles": {
                    "cliente": reserva.nombre_cliente,
                    "alojamiento": reserva.nombre_alojamiento,
                    "fechas": f"{reserva.fecha_inicio} al {reserva.fecha_fin}",
                    "huespedes": f"{reserva.num_adultos} adultos, {reserva.num_ninos} niños"
                }
            }
        else:
            raise HTTPException(status_code=500, detail=f"Error creando reserva: {resultado['error']}")
            
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error en endpoint de reserva: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/procesar-fechas")
def process_dates(input_data: DateProcessingInput):
    """Procesa texto con fechas naturales"""
    resultado = procesador_fechas.procesar_fechas_naturales(input_data.texto_fechas)
    return resultado

@app.get("/health")
def health_check():
    """Endpoint de verificación de salud del sistema para Railway"""
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "environment": os.getenv('RAILWAY_ENVIRONMENT', 'local'),
        "port": os.getenv('PORT', '8000'),
        "components": {
            "database": db_connection,
            "langchain": LANGCHAIN_AVAILABLE,
            "agent": agent_executor is not None,
            "openai_configured": openai_api_key is not None and openai_api_key != "your-openai-api-key-here"
        },
        "message": "API del Camping La Rosaleda funcionando correctamente"
    }

# ===============================================
# MANEJO DE ERRORES
# ===============================================

@app.exception_handler(404)
async def not_found_handler(request, exc):
    return {"error": "Endpoint no encontrado", "status": 404}

@app.exception_handler(500)
async def internal_error_handler(request, exc):
    return {"error": "Error interno del servidor", "status": 500}

# ===============================================
# INICIALIZACIÓN DEL SERVIDOR
# ===============================================

if __name__ == "__main__":
    # Configuración para Railway y producción
    port = int(os.getenv("PORT", 8000))
    host = "0.0.0.0"  # Railway necesita que escuche en todas las interfaces
    
    print("🚀 Iniciando servidor completo del Camping La Rosaleda...")
    print(f"🌐 Entorno: {'Railway' if os.getenv('RAILWAY_ENVIRONMENT') else 'Local'}")
    print(f"🌐 Host: {host}:{port}")
    print(f"🤖 Chatbot inteligente: {'✅ Disponible' if LANGCHAIN_AVAILABLE else '❌ No disponible'}")
    print(f"🗄️ Base de datos: {'✅ Conectada' if db_connection else '❌ No conectada'}")
    print(f"🔧 Agente avanzado: {'✅ Configurado' if agent_executor is not None else '❌ No disponible'}")
    print("📝 Funcionalidades habilitadas:")
    print("   - Sistema de chat inteligente con RAG")
    print("   - Consulta avanzada de alojamientos")
    print("   - Verificación de precios y disponibilidad")
    print("   - Procesamiento de fechas naturales")
    print("   - Sistema completo de reservas")
    print("   - API REST completa")
    
    # Configuración específica para Railway
    uvicorn.run(
        "main:app", 
        host=host, 
        port=port, 
        reload=False,  # Desactivar reload en producción
        workers=1,     # Railway funciona mejor con 1 worker
        access_log=True,
        log_level="info"
    )
