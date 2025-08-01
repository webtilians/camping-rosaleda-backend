#!/usr/bin/env python3
"""
Script de testing para las funcionalidades de fechas naturales del chatbot
Permite probar todas las funciones antes de implementar en main.py
"""

from datetime import datetime, date, timedelta
import sys
import os

# Agregar el directorio del procesador de fechas al path
sys.path.append('.')

# Importar el procesador de fechas naturales
from natural_date_processor import ProcesadorFechasNaturales, convertir_fecha_natural_a_iso, extraer_fechas_del_texto

def test_casos_basicos():
    """Prueba casos básicos de fechas naturales"""
    print("🧪 TESTING CASOS BÁSICOS")
    print("=" * 50)
    
    procesador = ProcesadorFechasNaturales()
    fecha_test = date(2025, 7, 28)  # Lunes
    procesador.establecer_fecha_referencia(fecha_test)
    
    casos_test = [
        ("hoy", "Debería ser 2025-07-28"),
        ("mañana", "Debería ser 2025-07-29"),
        ("pasado mañana", "Debería ser 2025-07-30"),
        ("el próximo viernes", "Debería ser 2025-08-01"),
        ("el lunes", "Debería ser 2025-08-04 (próximo lunes)"),
        ("en 5 días", "Debería ser 2025-08-02"),
        ("en 2 semanas", "Debería ser 2025-08-11"),
        ("15 de julio", "Debería ser 2025-07-15 o 2026-07-15"),
        ("25/12", "Debería ser 2025-12-25"),
        ("1/8/2025", "Debería ser 2025-08-01")
    ]
    
    for texto, esperado in casos_test:
        resultado = procesador.procesar_fecha_individual(texto)
        print(f"📝 '{texto}' → {resultado} ({esperado})")
    
    print()

def test_rangos_fechas():
    """Prueba rangos de fechas"""
    print("🧪 TESTING RANGOS DE FECHAS")
    print("=" * 50)
    
    procesador = ProcesadorFechasNaturales()
    fecha_test = date(2025, 7, 28)  # Lunes
    procesador.establecer_fecha_referencia(fecha_test)
    
    casos_test = [
        "del 15 al 20 de agosto",
        "del lunes al miércoles",
        "del 1 al 7 de septiembre",
        "desde mañana hasta el viernes",
        "del 10/8 al 15/8"
    ]
    
    for texto in casos_test:
        inicio, fin = procesador.procesar_rango_fechas(texto)
        print(f"📝 '{texto}' → {inicio} al {fin}")
    
    print()

def test_duraciones():
    """Prueba procesamiento de duraciones"""
    print("🧪 TESTING DURACIONES")
    print("=" * 50)
    
    procesador = ProcesadorFechasNaturales()
    
    casos_test = [
        "por 5 noches",
        "una semana",
        "dos semanas",
        "fin de semana",
        "por 10 días",
        "3 noches"
    ]
    
    for texto in casos_test:
        duracion = procesador.procesar_duracion(texto)
        print(f"📝 '{texto}' → {duracion} noches")
    
    print()

def test_casos_complejos():
    """Prueba casos complejos de uso real"""
    print("🧪 TESTING CASOS COMPLEJOS")
    print("=" * 50)
    
    procesador = ProcesadorFechasNaturales()
    fecha_test = date(2025, 7, 28)  # Lunes
    procesador.establecer_fecha_referencia(fecha_test)
    
    casos_test = [
        "quiero reservar por una semana desde mañana",
        "del próximo viernes al domingo",
        "fin de semana del 15 al 17 de agosto",
        "por 3 noches desde el lunes",
        "del 1 de agosto por dos semanas",
        "desde hoy hasta el 5 de agosto"
    ]
    
    for texto in casos_test:
        resultado = procesador.procesar_texto_completo(texto)
        print(f"📝 '{texto}':")
        print(f"   • Inicio: {resultado['fecha_inicio']}")
        print(f"   • Fin: {resultado['fecha_fin']}")
        print(f"   • Duración: {resultado['duracion_noches']} noches")
        if resultado['interpretacion']:
            print(f"   • Interpretación: {'; '.join(resultado['interpretacion'])}")
        print()

def test_conversiones_iso():
    """Prueba conversiones a formato ISO"""
    print("🧪 TESTING CONVERSIONES ISO")
    print("=" * 50)
    
    casos_test = [
        "hoy",
        "mañana",
        "15 de julio",
        "25/12/2025",
        "el próximo viernes",
        "2025-08-15"  # Ya en formato ISO
    ]
    
    for texto in casos_test:
        iso_fecha = convertir_fecha_natural_a_iso(texto)
        print(f"📝 '{texto}' → '{iso_fecha}'")
    
    print()

def test_interactivo():
    """Modo interactivo para testing manual"""
    print("🧪 MODO INTERACTIVO")
    print("=" * 50)
    print("Introduce expresiones de fecha para probar (escribe 'salir' para terminar):")
    print("Ejemplos: 'hoy', 'del lunes al miércoles', 'por una semana desde mañana'")
    print()
    
    procesador = ProcesadorFechasNaturales()
    
    while True:
        try:
            entrada = input("💬 Ingresa una fecha: ").strip()
            
            if entrada.lower() in ['salir', 'exit', 'quit', '']:
                break
            
            # Probar extracción completa
            resultado = procesador.procesar_texto_completo(entrada)
            
            print(f"📅 Resultado para '{entrada}':")
            
            if resultado['fecha_inicio']:
                print(f"   ✅ Fecha inicio: {resultado['fecha_inicio']}")
            
            if resultado['fecha_fin']:
                print(f"   ✅ Fecha fin: {resultado['fecha_fin']}")
            
            if resultado['duracion_noches']:
                print(f"   ✅ Duración: {resultado['duracion_noches']} noches")
            
            if resultado['interpretacion']:
                print(f"   💭 Interpretación: {'; '.join(resultado['interpretacion'])}")
            
            if not any([resultado['fecha_inicio'], resultado['fecha_fin'], resultado['duracion_noches']]):
                print("   ❌ No se pudo procesar")
            
            # También mostrar conversión ISO
            iso_fecha = convertir_fecha_natural_a_iso(entrada)
            print(f"   🔄 Conversión ISO: '{iso_fecha}'")
            print()
            
        except KeyboardInterrupt:
            print("\n👋 ¡Hasta luego!")
            break
        except Exception as e:
            print(f"   ❌ Error: {e}")
            print()

def test_casos_camping():
    """Prueba casos específicos del chatbot del camping"""
    print("🧪 TESTING CASOS ESPECÍFICOS DEL CAMPING")
    print("=" * 50)
    
    # Simular consultas típicas de clientes
    consultas_cliente = [
        "¿Está libre el Bungalow Luxe el próximo fin de semana?",
        "Quiero reservar una parcela grande por una semana desde mañana para 4 personas",
        "¿Cuánto cuesta el Bungalow Comfort el 15 de agosto?",
        "Necesito disponibilidad del lunes al viernes en julio",
        "Reservar del 1 al 7 de agosto",
        "¿Hay parcelas libres para este fin de semana?",
        "Busco alojamiento por dos semanas desde el próximo lunes",
        "¿Precios para agosto, por 10 noches?",
        "Del 25 de julio al 2 de agosto, ¿qué hay disponible?"
    ]
    
    procesador = ProcesadorFechasNaturales()
    
    for consulta in consultas_cliente:
        print(f"🎯 Consulta: '{consulta}'")
        resultado = extraer_fechas_del_texto(consulta)
        
        if resultado['fecha_inicio'] or resultado['fecha_fin'] or resultado['duracion_noches']:
            if resultado['fecha_inicio']:
                print(f"   📅 Inicio detectado: {resultado['fecha_inicio']}")
            if resultado['fecha_fin']:
                print(f"   📅 Fin detectado: {resultado['fecha_fin']}")
            if resultado['duracion_noches']:
                print(f"   ⏱️  Duración detectada: {resultado['duracion_noches']} noches")
            if resultado['interpretacion']:
                print(f"   💡 Interpretación: {'; '.join(resultado['interpretacion'])}")
        else:
            print("   ℹ️  No se detectaron fechas específicas")
        
        print()

def mostrar_menu():
    """Muestra el menú de opciones"""
    print("\n🏕️  TESTING FECHAS NATURALES - CAMPING LA ROSALEDA")
    print("=" * 60)
    print("Selecciona una opción:")
    print("1. 🧪 Test casos básicos")
    print("2. 📅 Test rangos de fechas") 
    print("3. ⏱️  Test duraciones")
    print("4. 🔄 Test casos complejos")
    print("5. 📝 Test conversiones ISO")
    print("6. 🎯 Test casos específicos del camping")
    print("7. 💬 Modo interactivo")
    print("8. 🚀 Ejecutar todos los tests")
    print("9. ❌ Salir")
    print()

def main():
    """Función principal del testing"""
    while True:
        try:
            mostrar_menu()
            opcion = input("👉 Selecciona una opción (1-9): ").strip()
            
            if opcion == '1':
                test_casos_basicos()
            elif opcion == '2':
                test_rangos_fechas()
            elif opcion == '3':
                test_duraciones()
            elif opcion == '4':
                test_casos_complejos()
            elif opcion == '5':
                test_conversiones_iso()
            elif opcion == '6':
                test_casos_camping()
            elif opcion == '7':
                test_interactivo()
            elif opcion == '8':
                print("🚀 EJECUTANDO TODOS LOS TESTS")
                print("=" * 60)
                test_casos_basicos()
                test_rangos_fechas()
                test_duraciones()
                test_casos_complejos()
                test_conversiones_iso()
                test_casos_camping()
                print("✅ Todos los tests completados!")
            elif opcion == '9':
                print("👋 ¡Hasta luego!")
                break
            else:
                print("❌ Opción no válida. Selecciona un número del 1 al 9.")
            
            input("\n⏸️  Presiona Enter para continuar...")
            
        except KeyboardInterrupt:
            print("\n👋 ¡Hasta luego!")
            break
        except Exception as e:
            print(f"❌ Error: {e}")
            input("\n⏸️  Presiona Enter para continuar...")

if __name__ == "__main__":
    # Verificar que existe el archivo del procesador
    if not os.path.exists('natural_date_processor.py'):
        print("❌ Error: No se encontró el archivo 'natural_date_processor.py'")
        print("📋 Pasos para usar este script:")
        print("1. Guarda el primer artifact como 'natural_date_processor.py'")
        print("2. Ejecuta este script de testing")
        print("3. Una vez probado, implementa las modificaciones en main.py")
        sys.exit(1)
    
    main()
