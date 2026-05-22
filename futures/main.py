import os
import sys
import time
import concurrent.futures

# Adiciona o diretório pai ao sys.path para permitir a importação de utils
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from utils.helpers import get_pokemon_list, get_pokemon_image_url, download_image

def process_single_pokemon(pokemon, output_dir):
    """
    Função de worker para processar um único Pokémon.
    Diferente da implementação bruta de threading, esta função não
    precisa saber sobre filas ou segurança de threads. Ela simplesmente
    recebe a entrada, faz o trabalho e retorna um resultado.
    """
    name = pokemon.get('name')
    url = pokemon.get('url')
    
    # 1. E/S de Rede: Busca detalhes
    image_url = get_pokemon_image_url(url)
    
    if image_url:
        filename = f"{name}.png"
        save_path = os.path.join(output_dir, filename)
        
        # 2. E/S de Rede e E/S de Disco: Baixa e salva
        if download_image(image_url, save_path):
            return name # Retorna indicador de sucesso
            
    return None # Retorna indicador de falha

def run_futures_download(pokemon_list, worker_count, output_dir):
    """
    Executa o processo de download usando concurrent.futures.ThreadPoolExecutor.
    """
    print(f"\n--- Running with {worker_count} workers ---")
    
    success_list = []
    start_time = time.time()
    
    # ThreadPoolExecutor atua como uma interface de alto nível sobre threading bruto.
    # A instrução 'with' garante que as threads sejam limpas prontamente após a execução.
    with concurrent.futures.ThreadPoolExecutor(max_workers=worker_count) as executor:
        
        # Usamos executor.submit() para agendar a execução da função de worker.
        # Ela retorna um objeto 'Future' representando o resultado eventual.
        # Construímos um dicionário mapeando cada Future de volta aos dados do Pokémon
        # para que possamos rastrear qual causou um erro caso algo falhe.
        future_to_pokemon = {
            executor.submit(process_single_pokemon, pokemon, output_dir): pokemon
            for pokemon in pokemon_list
        }
        
        # as_completed() gera futures assim que terminam, independentemente da
        # ordem em que foram submetidas.
        for future in concurrent.futures.as_completed(future_to_pokemon):
            pokemon = future_to_pokemon[future]
            try:
                # .result() nos dá o valor de retorno de process_single_pokemon()
                # Se uma exceção foi lançada dentro da thread, chamar .result()
                # relançará essa mesma exceção exata aqui na thread principal.
                result = future.result()
                if result:
                    success_list.append(result)
            except Exception as exc:
                print(f"Pokemon {pokemon.get('name')} generated an exception: {exc}")
                
    end_time = time.time()
    total_time = end_time - start_time
    
    print(f"Successfully downloaded {len(success_list)} images.")
    print(f"Execution time ({worker_count} workers): {total_time:.2f} seconds")

def main():
    print("Starting concurrent.futures Pokemon image download...")
    
    # Garante que o diretório de saída do futures exista
    output_dir = os.path.join("images", "futures")
    os.makedirs(output_dir, exist_ok=True)
    
    pokemon_list = get_pokemon_list(limit=100)
    
    if not pokemon_list:
        print("Failed to retrieve Pokemon list. Exiting.")
        return
        
    print(f"Successfully retrieved {len(pokemon_list)} Pokemon to process.")
    
    # Configura e executa as diferentes contagens de workers
    worker_counts = [2, 4, 8]
    
    for count in worker_counts:
        run_futures_download(pokemon_list, count, output_dir)

if __name__ == "__main__":
    main()
