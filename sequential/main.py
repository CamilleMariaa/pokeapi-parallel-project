import os
import sys
import time

# Adiciona o diretório pai ao sys.path para permitir a importação de utils
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from utils.helpers import get_pokemon_list, get_pokemon_image_url, download_image

def main():
    print("Starting sequential Pokemon image download...")
    
    # 1. Garante que o diretório de saída exista usando os.makedirs
    output_dir = os.path.join("images", "sequential")
    os.makedirs(output_dir, exist_ok=True)
    
    # Mede o tempo de execução
    start_time = time.time()
    
    # 2. Obtém a lista de 100 Pokémon
    pokemon_list = get_pokemon_list(limit=100)
    
    if not pokemon_list:
        print("Failed to retrieve Pokemon list. Exiting.")
        return
        
    print(f"Successfully retrieved {len(pokemon_list)} Pokemon. Downloading images...")
    
    # 3. Processa cada Pokémon sequencialmente
    success_count = 0
    for pokemon in pokemon_list:
        name = pokemon.get('name')
        url = pokemon.get('url')
        
        # Passo 1: Acessa a URL do Pokémon e Passo 2: recupera sprites.front_default
        image_url = get_pokemon_image_url(url)
        
        if image_url:
            # Passo 3 & 4: Baixa a imagem e a salva localmente no disco
            filename = f"{name}.png"
            save_path = os.path.join(output_dir, filename)
            
            if download_image(image_url, save_path):
                print(f"Downloaded: {name}.png")
                success_count += 1
            else:
                print(f"Failed to download image for: {name}")
        else:
            print(f"No image URL found for: {name}")
            
    # Calcula o tempo total de execução
    end_time = time.time()
    total_time = end_time - start_time
    
    print("\n--- Download Complete ---")
    print(f"Successfully downloaded {success_count} images.")
    print(f"Total execution time: {total_time:.2f} seconds")

if __name__ == "__main__":
    main()
