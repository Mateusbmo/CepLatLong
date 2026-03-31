import requests
import time
import csv
from geopy.geocoders import Nominatim
from geopy.exc import GeocoderTimedOut, GeocoderServiceError


geolocator = Nominatim(user_agent="meu_conversor_lote_app")

def buscar_endereco_por_cep(cep):
    cep = str(cep).replace("-", "").strip().zfill(8)
    url = f"https://viacep.com.br/ws/{cep}/json/"
    
    try:
        response = requests.get(url, timeout=5)
        dados = response.json()
        
        if "erro" in dados:
            return None, None
            
        endereco_completo = f"{dados.get('logradouro', '')}, {dados.get('bairro', '')}, {dados.get('localidade', '')} - {dados.get('uf', '')}, Brasil"
        endereco_cidade = f"{dados.get('localidade', '')} - {dados.get('uf', '')}, Brasil"
        
       
        return endereco_completo.strip(", "), endereco_cidade
    except requests.RequestException:
        return None, None

def buscar_coordenadas(endereco_completo, endereco_cidade):
    try:
       
        localizacao = geolocator.geocode(endereco_completo, timeout=10)
        
       
        if not localizacao and endereco_cidade:
            localizacao = geolocator.geocode(endereco_cidade, timeout=10)
            
        if localizacao:
            return localizacao.latitude, localizacao.longitude
        return None, None
        
    except (GeocoderTimedOut, GeocoderServiceError):
       
        return None, None

lista_ceps = [
    "08220000", "78850000", "89295000", "89580000", "18150000", "88750000", "89270000", "89620000", 
    "89520000", "65110000", "89245000", "88200000", "65130000", "88820000", "62870000", "89500000"
  
]

if __name__ == "__main__":
    nome_arquivo = 'resultado_ceps.csv'
    
    print(f"Iniciando conversão de {len(lista_ceps)} CEPs...")
    print("Isso pode levar alguns minutos...\n")
    
    with open(nome_arquivo, mode='w', newline='', encoding='utf-8') as arquivo_csv:
        escritor = csv.writer(arquivo_csv, delimiter=';')
        escritor.writerow(['CEP', 'Endereco_Completo', 'Latitude', 'Longitude'])
        
        for i, cep in enumerate(lista_ceps, 1):
            print(f"[{i}/{len(lista_ceps)}] CEP: {cep}...", end=" ")
            
            endereco_completo, endereco_cidade = buscar_endereco_por_cep(cep)
            
            if endereco_completo:
                lat, lon = buscar_coordenadas(endereco_completo, endereco_cidade)
                
                if lat and lon:
                    escritor.writerow([cep, endereco_completo, lat, lon])
                    print("✅ OK")
                else:
                    escritor.writerow([cep, endereco_completo, 'FALHA NA COORDENADA', 'FALHA NA COORDENADA'])
                    print("⚠️ Endereço achado, mas coordenada falhou")
            else:
                escritor.writerow([cep, 'CEP INVÁLIDO', '', ''])
                print("❌ CEP não existe")
                
            time.sleep(1.5)
            
    print(f"\n✅ Sucesso! Resultados no arquivo '{nome_arquivo}'.")