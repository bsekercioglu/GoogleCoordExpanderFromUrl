import pandas as pd
import requests
import re
import time
import sys
import os
from urllib.parse import urlparse, parse_qs
from dotenv import load_dotenv

load_dotenv()

def expand_short_url(short_url):
    try:
        response = requests.head(short_url, allow_redirects=True, timeout=10)
        return response.url
    except Exception as e:
        print(f"Error expanding URL ({short_url}): {e}")
        return None

def extract_coordinates_from_url(url):
    if not url:
        return None, None
    
    match = re.search(r'/search/([+-]?\d+\.?\d*),\+?([+-]?\d+\.?\d*)(?:\?|$)', url)
    if match:
        try:
            return float(match.group(1)), float(match.group(2))
        except ValueError:
            pass
    
    match = re.search(r'@(-?\d+\.?\d*),(-?\d+\.?\d*)', url)
    if match:
        try:
            return float(match.group(1)), float(match.group(2))
        except ValueError:
            pass
    
    parsed = urlparse(url)
    query_params = parse_qs(parsed.query)
    
    if 'q' in query_params:
        coords = query_params['q'][0].split(',')
        if len(coords) == 2:
            try:
                return float(coords[0]), float(coords[1])
            except ValueError:
                pass
    
    if 'center' in query_params:
        coords = query_params['center'][0].split(',')
        if len(coords) == 2:
            try:
                return float(coords[0]), float(coords[1])
            except ValueError:
                pass
    
    return None, None

def get_address_from_coordinates_google(lat, lng, api_key=None):
    try:
        if not api_key:
            return None
        
        url = "https://maps.googleapis.com/maps/api/geocode/json"
        params = {'latlng': f"{lat},{lng}", 'language': 'tr', 'key': api_key}
        
        response = requests.get(url, params=params, timeout=10)
        response.raise_for_status()
        data = response.json()
        
        if data.get('status') != 'OK' or not data.get('results'):
            return None
        
        result = data['results'][0]
        address_components = result.get('address_components', [])
        formatted_address = result.get('formatted_address', '')
        
        info = {
            'sokak': '', 'bina_no': '', 'mahalle': '', 'ilce': '', 
            'il': '', 'posta_kodu': '', 'tam_adres': formatted_address
        }
        
        for component in address_components:
            types = component.get('types', [])
            name = component.get('long_name', '')
            
            if 'street_number' in types:
                info['bina_no'] = name
            elif 'route' in types:
                info['sokak'] = name
            elif 'administrative_area_level_4' in types:
                info['mahalle'] = name
            elif 'administrative_area_level_2' in types:
                info['ilce'] = name
            elif 'administrative_area_level_1' in types:
                info['il'] = name
            elif 'postal_code' in types:
                info['posta_kodu'] = name
        
        if not info['mahalle']:
            for component in address_components:
                types = component.get('types', [])
                name = component.get('long_name', '')
                if 'sublocality_level_1' in types:
                    info['mahalle'] = name
                    break
                elif 'sublocality' in types:
                    if 'mahalle' in name.lower() or 'mahallesi' in name.lower():
                        info['mahalle'] = name
                        break
        
        return info
    except:
        return None

def get_address_from_coordinates(lat, lng, google_api_key=None):
    if google_api_key:
        res = get_address_from_coordinates_google(lat, lng, google_api_key)
        if res: return res
    
    try:
        url = "https://nominatim.openstreetmap.org/reverse"
        params = {'lat': lat, 'lon': lng, 'format': 'json', 'addressdetails': 1, 'accept-language': 'tr'}
        headers = {'User-Agent': 'Mozilla/5.0'}
        
        response = requests.get(url, params=params, headers=headers, timeout=10)
        data = response.json()
        address = data.get('address', {})
        
        il = address.get('state', '') or address.get('province', '')
        ilce = address.get('county', '') or address.get('district', '')
        mahalle = address.get('neighbourhood', '') or address.get('suburb', '') or address.get('village', '')
        sokak = address.get('road', '')
        bina_no = address.get('house_number', '')
        posta_kodu = address.get('postcode', '')
        
        parts = []
        if sokak: parts.append(f"{sokak} No:{bina_no}" if bina_no else sokak)
        if mahalle and mahalle != ilce: parts.append(mahalle)
        if ilce: parts.append(ilce)
        if il: parts.append(il)
        
        return {
            'sokak': sokak, 'bina_no': bina_no, 'mahalle': mahalle, 
            'ilce': ilce, 'il': il, 'posta_kodu': posta_kodu, 
            'tam_adres': ", ".join(parts) if parts else data.get('display_name', '')
        }
    except:
        return None

def main():
    api_key = os.getenv('GOOGLE_API_KEY')
    
    try:
        df = pd.read_excel('KONUMLAR.xlsx', engine='openpyxl')
        apartment_col = df.columns[0]
        url_col = next((c for c in df.columns if df[c].dtype == 'object' and any(x in str(df[c].iloc[0]) for x in ['maps', 'goo.gl'])), df.columns[1])
        
        results = []
        for index, row in df.iterrows():
            name = str(row[apartment_col]) if pd.notna(row[apartment_col]) else f"Row {index+1}"
            short_url = str(row[url_col])
            
            if not short_url or short_url == 'nan': continue
            
            print(f"Processing: {name}")
            expanded = expand_short_url(short_url)
            if not expanded: continue
            
            lat, lng = extract_coordinates_from_url(expanded)
            if lat is None: continue
            
            addr = get_address_from_coordinates(lat, lng, api_key)
            
            res = {
                'Apartman': name, 'Enlem': lat, 'Boylam': lng,
                'Sokak': addr.get('sokak', '') if addr else '',
                'Bina/Kapı No': addr.get('bina_no', '') if addr else '',
                'Mahalle': addr.get('mahalle', '') if addr else '',
                'İlçe': addr.get('ilce', '') if addr else '',
                'İl': addr.get('il', '') if addr else '',
                'Posta Kodu': addr.get('posta_kodu', '') if addr else '',
                'Tam Adres': addr.get('tam_adres', '') if addr else '',
                'URL': expanded
            }
            results.append(res)
            print(f"✓ {name}: {lat}, {lng}")
            time.sleep(1)
        
        if results:
            pd.DataFrame(results).to_excel('SONUCLAR.xlsx', index=False, engine='openpyxl')
            print("\nSaved to SONUCLAR.xlsx")
            
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    main()
