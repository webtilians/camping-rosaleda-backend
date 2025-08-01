#!/usr/bin/env python3
# test_railway.py - Simular entorno de Railway localmente

import os
import subprocess
import sys

def simular_railway():
    """Simula el entorno de Railway localmente"""
    print("🚂 Simulando entorno de Railway...")
    
    # Configurar variables de entorno como Railway
    os.environ["PORT"] = "8000"
    os.environ["RAILWAY_ENVIRONMENT"] = "development"
    os.environ["PYTHONUNBUFFERED"] = "1"
    os.environ["PYTHONDONTWRITEBYTECODE"] = "1"
    
    # Verificar que existe la base de datos
    if not os.path.exists("rosaleda_camping_new.db"):
        print("❌ Error: No se encontró rosaleda_camping_new.db")
        return False
    
    # Verificar requirements.txt
    if not os.path.exists("requirements.txt"):
        print("❌ Error: No se encontró requirements.txt")
        return False
    
    print("✅ Archivos necesarios encontrados")
    print("🔧 Variables de entorno configuradas:")
    print(f"   PORT: {os.environ.get('PORT')}")
    print(f"   RAILWAY_ENVIRONMENT: {os.environ.get('RAILWAY_ENVIRONMENT')}")
    print(f"   OPENAI_API_KEY: {'✅ Configurada' if os.environ.get('OPENAI_API_KEY') else '❌ No configurada'}")
    
    # Ejecutar la aplicación
    print("🚀 Iniciando aplicación...")
    try:
        subprocess.run([sys.executable, "main.py"], check=True)
    except KeyboardInterrupt:
        print("\\n⏹️ Aplicación detenida por el usuario")
    except subprocess.CalledProcessError as e:
        print(f"❌ Error ejecutando la aplicación: {e}")
        return False
    
    return True

if __name__ == "__main__":
    print("🧪 Test de compatibilidad con Railway")
    print("=" * 50)
    
    if simular_railway():
        print("✅ La aplicación es compatible con Railway")
    else:
        print("❌ Problemas de compatibilidad encontrados")
