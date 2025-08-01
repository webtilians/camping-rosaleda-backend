# 🏕️ API del Chatbot del Camping La Rosaleda

API FastAPI completa para un chatbot inteligente del Camping La Rosaleda con funcionalidades avanzadas de reservas, consulta de alojamientos y procesamiento de lenguaje natural.

## ✨ Características Principales

- **🤖 Chatbot Inteligente**: Powered by LangChain y OpenAI GPT-4 con RAG
- **🗄️ Base de Datos**: SQLite optimizada con información completa del camping
- **🌐 API REST**: Endpoints completos y documentados
- **📅 Procesamiento de Fechas**: Interpreta fechas en lenguaje natural ("mañana", "próximo viernes", etc.)
- **📝 Sistema de Reservas**: Gestión completa con validaciones
- **☁️ Cloud Ready**: Configurado para despliegue en Railway

## 🚀 Instalación y Configuración

### Requisitos Previos
- Python 3.9+
- Cuenta de OpenAI (opcional, para modo inteligente)

### Instalación Local

```bash
# 1. Clonar e instalar dependencias
git clone <tu-repositorio>
cd backend
pip install -r requirements.txt

# 2. Configurar variables de entorno
copy .env.railway .env
# Editar .env con tu OPENAI_API_KEY

# 3. Ejecutar la aplicación
python main.py
```

### Despliegue en Railway
Ver [README_RAILWAY.md](README_RAILWAY.md) para instrucciones detalladas.

## 📁 Estructura del Proyecto (Limpia)

```
├── main.py                    # 🚀 Aplicación principal FastAPI
├── requirements.txt           # 📦 Dependencias del proyecto
├── rosaleda_camping_new.db   # 🗄️ Base de datos SQLite
├── .env                      # 🔧 Variables de entorno (local)
├── .env.railway              # ☁️ Variables de entorno (Railway)
├── .gitignore               # 🚫 Archivos ignorados por Git
├── Procfile                 # ☁️ Comando de inicio para Railway
├── railway.toml             # ☁️ Configuración de Railway
├── nixpacks.toml           # ☁️ Configuración de build
├── README.md               # 📖 Documentación principal
├── README_RAILWAY.md       # ☁️ Guía de despliegue
├── test_natural_dates.py   # 🧪 Tests para fechas naturales
└── test_railway.py         # 🧪 Tests para Railway
```

## 🌐 API Endpoints

| Endpoint | Método | Descripción |
|----------|--------|-------------|
| `/` | GET | Información y estado del servidor |
| `/health` | GET | Health check para Railway |
| `/chat` | POST | Chat con el agente inteligente |
| `/alojamientos` | GET | Lista completa de alojamientos |
| `/alojamientos/{id}/precios` | GET | Precios de alojamiento específico |
| `/disponibilidad` | POST | Verificar disponibilidad |
| `/reserva` | POST | Crear nueva reserva |
| `/procesar-fechas` | POST | Procesar fechas en lenguaje natural |

## 🔧 Modos de Funcionamiento

### Modo Inteligente ✅
- OpenAI API key configurada
- Chatbot completo con LangChain
- Procesamiento avanzado de consultas
- RAG (Retrieval-Augmented Generation)

### Modo Básico ⚡
- Sin API key de OpenAI
- Funcionalidades esenciales disponibles
- Respuestas predefinidas inteligentes
- Todas las consultas REST funcionan

## 🗄️ Base de Datos

Tablas principales:
- **`alojamientos`** - Bungalows, parcelas y tiny houses
- **`precios_temporadas`** - Tarifas por período
- **`precios_tinys`** - Precios específicos tiny houses
- **`suplementos_bungalows`** - Servicios adicionales
- **`reservas`** - Sistema completo de reservas

## 🧪 Testing

```bash
# Test de fechas naturales
python test_natural_dates.py

# Test de Railway (simula entorno cloud)
python test_railway.py
```

## 🚀 Despliegue en Producción

### Railway (Recomendado)
1. Seguir guía en [README_RAILWAY.md](README_RAILWAY.md)
2. Configurar `OPENAI_API_KEY` en variables de entorno
3. Deploy automático desde GitHub

### Otros Servicios Cloud
- Compatible con Heroku, Render, DigitalOcean App Platform
- Usar configuración de `Procfile` y variables de entorno

## 🤝 Contribuir

1. Fork el proyecto
2. Crea una rama: `git checkout -b feature/nueva-funcionalidad`
3. Commit: `git commit -m 'Añadir nueva funcionalidad'`
4. Push: `git push origin feature/nueva-funcionalidad`
5. Pull Request

## 📄 Licencia

Este proyecto está bajo la licencia MIT - ver archivo LICENSE para detalles.

---

**🏕️ Camping La Rosaleda** - Sistema de reservas inteligente
