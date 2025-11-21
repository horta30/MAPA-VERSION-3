#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Procesador de archivos KMZ para mapa MTB Arauco
Convierte KMZ a GeoJSON optimizado con metadata extraída de nombres de archivo
"""

import os
import json
import zipfile
import xml.etree.ElementTree as ET
from pathlib import Path
import re

def parse_filename(filename):
    """
    Extrae metadata del nombre del archivo
    Formato: CLUB_DISCIPLINA_UBICACION_NOMBRE_DIFICULTAD.kmz
    """
    # Remover extensión y espacios extra
    base = filename.replace('.kmz', '').strip()
    
    # Dividir por guiones bajos
    parts = base.split('_')
    
    metadata = {
        'club': '',
        'disciplina': '',
        'ubicacion': '',
        'nombre': '',
        'dificultad': ''
    }
    
    # Extraer dificultad (último elemento que sea VERDE, AZUL o NEGRO)
    dificultad_pattern = r'(VERDE|AZUL|NEGRO|VERDE-AZUL-NEGRO)'
    for i in range(len(parts)-1, -1, -1):
        if re.search(dificultad_pattern, parts[i], re.IGNORECASE):
            dif = parts[i].strip()
            if 'VERDE-AZUL-NEGRO' in dif.upper():
                metadata['dificultad'] = 'multiple'
            elif 'VERDE' in dif.upper():
                metadata['dificultad'] = 'verde'
            elif 'AZUL' in dif.upper():
                metadata['dificultad'] = 'azul'
            elif 'NEGRO' in dif.upper():
                metadata['dificultad'] = 'negro'
            parts = parts[:i]
            break
    
    # Extraer disciplina (XC o DH)
    for i, part in enumerate(parts):
        if 'XC' in part.upper() or 'DH' in part.upper():
            if 'XC' in part.upper():
                metadata['disciplina'] = 'XC'
            elif 'DH' in part.upper():
                metadata['disciplina'] = 'DH'
            
            # Club es todo antes de la disciplina
            if i > 0:
                metadata['club'] = '_'.join(parts[:i]).strip()
            
            # Ubicación y nombre son después
            if i + 1 < len(parts):
                metadata['ubicacion'] = parts[i+1].strip()
            if i + 2 < len(parts):
                metadata['nombre'] = '_'.join(parts[i+2:]).strip()
            break
    
    return metadata

def extract_kml_from_kmz(kmz_path):
    """Extrae doc.kml de un archivo KMZ"""
    with zipfile.ZipFile(kmz_path, 'r') as z:
        # Buscar archivo .kml dentro del KMZ
        kml_file = None
        for name in z.namelist():
            if name.endswith('.kml'):
                kml_file = name
                break
        
        if kml_file:
            return z.read(kml_file).decode('utf-8', errors='ignore')
    return None

def parse_kml_coordinates(kml_text):
    """
    Parsea coordenadas de KML
    Retorna lista de [lon, lat, elevation]
    """
    # Limpiar namespace si está mal formado
    kml_text_clean = re.sub(r'xmlns:gx="[^"]*"', '', kml_text)
    kml_text_clean = re.sub(r'xmlns="[^"]*"', '', kml_text_clean)
    kml_text_clean = re.sub(r'<gx:', '<', kml_text_clean)
    kml_text_clean = re.sub(r'</gx:', '</', kml_text_clean)
    
    try:
        root = ET.fromstring(kml_text_clean)
    except ET.ParseError as e:
        print(f"      ⚠️  Error parsing XML: {e}")
        return []
    
    # Buscar todas las coordenadas (sin namespace)
    coords_elements = root.findall('.//coordinates')
    
    all_coordinates = []
    
    for coords_elem in coords_elements:
        if coords_elem.text:
            coords_text = coords_elem.text.strip()
            
            # Dividir coordenadas (espacio o newline)
            coord_pairs = coords_text.replace('\n', ' ').split()
            
            for pair in coord_pairs:
                if pair.strip():
                    parts = pair.strip().split(',')
                    if len(parts) >= 2:
                        try:
                            lon = round(float(parts[0]), 6)
                            lat = round(float(parts[1]), 6)
                            elev = round(float(parts[2]), 1) if len(parts) > 2 else 0
                            all_coordinates.append([lon, lat, elev])
                        except ValueError:
                            continue
    
    return all_coordinates

def parse_kml_name(kml_text):
    """Extrae el nombre del sendero del KML"""
    # Limpiar namespace
    kml_text_clean = re.sub(r'xmlns="[^"]*"', '', kml_text)
    kml_text_clean = re.sub(r'xmlns:gx="[^"]*"', '', kml_text_clean)
    
    try:
        root = ET.fromstring(kml_text_clean)
    except ET.ParseError:
        return None
    
    # Buscar <name> dentro de <Placemark>
    name_elem = root.find('.//Placemark/name')
    
    if name_elem is not None and name_elem.text:
        return name_elem.text.strip()
    
    # Si no, buscar en Document
    name_elem = root.find('.//Document/name')
    
    if name_elem is not None and name_elem.text:
        return name_elem.text.strip()
    
    return None

def calculate_distance(coords):
    """Calcula distancia aproximada en km"""
    from math import radians, cos, sin, sqrt, atan2
    
    if len(coords) < 2:
        return 0
    
    total_distance = 0
    R = 6371  # Radio de la Tierra en km
    
    for i in range(len(coords) - 1):
        lon1, lat1 = radians(coords[i][0]), radians(coords[i][1])
        lon2, lat2 = radians(coords[i+1][0]), radians(coords[i+1][1])
        
        dlat = lat2 - lat1
        dlon = lon2 - lon1
        
        a = sin(dlat/2)**2 + cos(lat1) * cos(lat2) * sin(dlon/2)**2
        c = 2 * atan2(sqrt(a), sqrt(1-a))
        
        total_distance += R * c
    
    return round(total_distance, 2)

def calculate_elevation_stats(coords):
    """Calcula desnivel positivo y negativo"""
    if len(coords) < 2:
        return 0, 0
    
    gain = 0
    loss = 0
    
    for i in range(len(coords) - 1):
        diff = coords[i+1][2] - coords[i][2]
        if diff > 0:
            gain += diff
        else:
            loss += abs(diff)
    
    return round(gain, 0), round(loss, 0)

def process_all_kmz():
    """Procesa todos los archivos KMZ"""
    
    kmz_files = sorted(Path('.').glob('*.kmz'))
    
    if not kmz_files:
        print("❌ No se encontraron archivos KMZ")
        return
    
    print(f"📁 Encontrados {len(kmz_files)} archivos KMZ\n")
    
    geojson = {
        "type": "FeatureCollection",
        "features": []
    }
    
    metadata_list = []
    sendero_id = 1
    
    for kmz_file in kmz_files:
        print(f"⚙️  Procesando: {kmz_file.name}")
        
        file_meta = parse_filename(kmz_file.name)
        kml_text = extract_kml_from_kmz(kmz_file)
        
        if not kml_text:
            print(f"   ⚠️  No se pudo extraer KML")
            continue
        
        coords = parse_kml_coordinates(kml_text)
        
        if not coords:
            print(f"   ⚠️  No se encontraron coordenadas")
            continue
        
        nombre_kml = parse_kml_name(kml_text)
        nombre_final = nombre_kml if nombre_kml else file_meta['nombre']
        
        distancia = calculate_distance(coords)
        desnivel_pos, desnivel_neg = calculate_elevation_stats(coords)
        
        feature = {
            "type": "Feature",
            "id": f"ruta-{sendero_id:03d}",
            "geometry": {
                "type": "LineString",
                "coordinates": coords
            },
            "properties": {
                "id": f"ruta-{sendero_id:03d}",
                "nombre": nombre_final,
                "club": file_meta['club'],
                "disciplina": file_meta['disciplina'],
                "ubicacion": file_meta['ubicacion'],
                "dificultad": file_meta['dificultad'],
                "distancia_km": distancia,
                "desnivel_pos": desnivel_pos,
                "desnivel_neg": desnivel_neg
            }
        }
        
        geojson['features'].append(feature)
        
        metadata_entry = {
            "id": f"ruta-{sendero_id:03d}",
            "nombre": nombre_final,
            "club": file_meta['club'],
            "disciplina": file_meta['disciplina'],
            "ubicacion": file_meta['ubicacion'],
            "dificultad": file_meta['dificultad'],
            "distancia_km": distancia,
            "desnivel_positivo": int(desnivel_pos),
            "desnivel_negativo": int(desnivel_neg),
            "archivo_kmz": f"kmz/{kmz_file.name}",
            "descripcion": f"Ruta de {file_meta['disciplina']} en {file_meta['ubicacion']}"
        }
        
        metadata_list.append(metadata_entry)
        
        print(f"   ✅ {nombre_final} | {distancia}km | +{int(desnivel_pos)}m/-{int(desnivel_neg)}m | {file_meta['dificultad'].upper()}")
        
        sendero_id += 1
    
    # Guardar GeoJSON minificado
    with open('rutas.geojson', 'w', encoding='utf-8') as f:
        json.dump(geojson, f, ensure_ascii=False, separators=(',', ':'))
    
    # Guardar metadata
    metadata_output = {
        "total_senderos": len(metadata_list),
        "senderos": metadata_list
    }
    
    with open('metadata.json', 'w', encoding='utf-8') as f:
        json.dump(metadata_output, f, ensure_ascii=False, indent=2)
    
    print(f"\n✅ Procesamiento completado!")
    print(f"   📄 rutas.geojson: {len(geojson['features'])} rutas")
    print(f"   📄 metadata.json: {len(metadata_list)} senderos")
    
    geojson_size = os.path.getsize('rutas.geojson') / 1024
    metadata_size = os.path.getsize('metadata.json') / 1024
    
    print(f"\n📊 Tamaños:")
    print(f"   rutas.geojson: {geojson_size:.1f} KB")
    print(f"   metadata.json: {metadata_size:.1f} KB")
    print(f"   Total: {geojson_size + metadata_size:.1f} KB")

if __name__ == '__main__':
    process_all_kmz()
