#!/usr/bin/env python3
"""
Script para limpiar el proyecto y eliminar archivos innecesarios
"""

import os
import shutil
from pathlib import Path

def cleanup_project():
    """Limpia el proyecto eliminando archivos innecesarios"""
    
    # Archivos a eliminar (versiones antiguas y archivos de prueba)
    files_to_remove = [
        "main_completo.py",
        "main_fixed.py", 
        "main_old.py",
        "main_old_railway.py",
        "main_simple.py",
        "database_setup.py",
        "database_setup_simple.py",
        "setup_completo.py",
        "setup_database_simple.py",
        "test_connection.py",
        "helper_functions.py",
        "natural_date_processor.py",
        "camping.db",
        "rosaleda_camping.db",
        "rosaleda_camping.db.backup_20250801_162055",
        "precios.xlsx",
        "iniciar_servidor.bat",
        "run.bat",
        "setup.bat",
        "README_ESPAÑOL.md",
        ".env.example"
    ]
    
    # Directorios a eliminar
    dirs_to_remove = [
        "__pycache__",
        "data"
    ]
    
    print("🧹 Iniciando limpieza del proyecto...")
    
    # Eliminar archivos
    for file_path in files_to_remove:
        if os.path.exists(file_path):
            try:
                os.remove(file_path)
                print(f"✅ Eliminado: {file_path}")
            except Exception as e:
                print(f"❌ Error eliminando {file_path}: {e}")
        else:
            print(f"⚠️  No encontrado: {file_path}")
    
    # Eliminar directorios
    for dir_path in dirs_to_remove:
        if os.path.exists(dir_path):
            try:
                shutil.rmtree(dir_path)
                print(f"✅ Eliminado directorio: {dir_path}")
            except Exception as e:
                print(f"❌ Error eliminando directorio {dir_path}: {e}")
        else:
            print(f"⚠️  No encontrado directorio: {dir_path}")
    
    print("\n📋 Archivos restantes:")
    remaining_files = []
    for item in os.listdir('.'):
        if os.path.isfile(item):
            remaining_files.append(item)
        elif os.path.isdir(item) and item != '.venv':
            remaining_files.append(f"{item}/")
    
    for file in sorted(remaining_files):
        print(f"   {file}")
    
    print(f"\n✅ Limpieza completada. Archivos restantes: {len(remaining_files)}")

if __name__ == "__main__":
    cleanup_project()
