# 🚀 Despliegue en Railway - Camping La Rosaleda

## 📋 Instrucciones de Despliegue

### 1. Preparar el proyecto

Asegúrate de que tienes estos archivos en tu repositorio:
- `main.py` - Aplicación principal
- `requirements.txt` - Dependencias de Python
- `Procfile` - Comando de inicio
- `railway.toml` - Configuración de Railway
- `nixpacks.toml` - Configuración de build
- `rosaleda_camping_new.db` - Base de datos SQLite
- `.env.railway` - Ejemplo de variables de entorno

### 2. Configurar Railway

1. **Crear cuenta en Railway**: https://railway.app
2. **Conectar tu repositorio de GitHub**
3. **Crear nuevo proyecto** desde GitHub

### 3. Configurar Variables de Entorno

En el panel de Railway, ve a **Variables** y agrega:

```
OPENAI_API_KEY=tu-api-key-de-openai-aqui
```

**⚠️ IMPORTANTE**: Sin la API key de OpenAI, el chatbot funcionará en modo básico.

### 4. Deploy Automático

Railway detectará automáticamente:
- ✅ `requirements.txt` para instalar dependencias Python
- ✅ `Procfile` para comando de inicio
- ✅ `railway.toml` para configuración
- ✅ Puerto dinámico (variable `$PORT`)

### 5. Verificar Deployment

Una vez desplegado, verifica:

- **Health Check**: `https://tu-app.railway.app/health`
- **API Docs**: `https://tu-app.railway.app/docs`
- **Chat Endpoint**: `https://tu-app.railway.app/chat`

## 🔧 Configuración del Frontend

Para conectar tu frontend con Railway, actualiza la URL base:

```javascript
const API_BASE_URL = 'https://tu-app.railway.app';
```

## 📝 Funcionalidades Disponibles

✅ **API REST completa**  
✅ **Chat inteligente con IA** (requiere OpenAI API Key)  
✅ **Base de datos SQLite** (incluida en el deployment)  
✅ **CORS configurado** para cualquier origen  
✅ **Health checks** automáticos  
✅ **Logs detallados**  

## 🚨 Troubleshooting

### Problema: App no inicia
- Verifica que `requirements.txt` esté completo
- Revisa los logs en Railway Dashboard

### Problema: Chatbot no funciona
- Asegúrate de configurar `OPENAI_API_KEY`
- Verifica en `/health` que `openai_configured: true`

### Problema: Base de datos no funciona
- Confirma que `rosaleda_camping_new.db` está en el repositorio
- Verifica en `/health` que `database: true`

## 📊 Monitoreo

Railway proporciona:
- 📈 **Métricas de CPU/RAM**
- 📝 **Logs en tiempo real**  
- 🔄 **Deploy automático** desde GitHub
- 💾 **Backups automáticos**

---

¡Tu API del Camping La Rosaleda estará disponible 24/7 en Railway! 🏕️✨
