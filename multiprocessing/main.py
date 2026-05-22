import os
import sys
import time
import multiprocessing

# Adiciona o diretório pai ao sys.path para permitir a importação de utils
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from utils.helpers import get_pokemon_list, get_pokemon_image_url, download_image

def process_single_pokemon_mp(args):
    """
    Função de worker para processar um único Pokémon para o multiprocessing.Pool.
    Como o pool.map() recebe uma função que aceita um único argumento,
    nós empacotamos nossos argumentos necessários (dados do Pokémon e diretório de saída)
    em uma única tupla.
    """
    pokemon, output_dir = args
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

def run_multiprocessing_download(pokemon_list, process_count, output_dir):
    """
    Executa o processo de download usando multiprocessing.Pool para distribuir
    cargas de trabalho entre processos inteiramente separados do sistema operacional.
    """
    print(f"\n--- Running with {process_count} processes ---")
    
    # Empacota os argumentos para a função map.
    # Criamos uma lista de tuplas contendo o dicionário do Pokémon e o caminho de salvamento.
    map_args = [(pokemon, output_dir) for pokemon in pokemon_list]
    
    start_time = time.time()
    
    # multiprocessing.Pool cria um pool de processos worker distintos.
    # O gerenciador de contexto 'with' garante que eles sejam finalizados de forma limpa ao terminar.
    with multiprocessing.Pool(processes=process_count) as pool:
        
        # pool.map() funciona como a função map() embutida, mas divide o
        # iterável em pedaços (chunks) e os envia para os processos worker.
        # Bloqueia o processo principal até que todos os workers tenham terminado.
        results = pool.map(process_single_pokemon_mp, map_args)
        
    # Filtra valores None (falhas) para obter nossa contagem final de sucessos
    success_list = [r for r in results if r is not None]
    
    end_time = time.time()
    total_time = end_time - start_time
    
    print(f"Successfully downloaded {len(success_list)} images.")
    print(f"Execution time ({process_count} processes): {total_time:.2f} seconds")

def main():
    print("Starting Multiprocessing Pokemon image download...")
    
    # Garante que o diretório de saída do multiprocessing exista
    output_dir = os.path.join("images", "multiprocessing")
    os.makedirs(output_dir, exist_ok=True)
    
    pokemon_list = get_pokemon_list(limit=100)
    
    if not pokemon_list:
        print("Failed to retrieve Pokemon list. Exiting.")
        return
        
    print(f"Successfully retrieved {len(pokemon_list)} Pokemon to process.")
    
    # Configura e executa as diferentes contagens de processos
    process_counts = [2, 4, 8]
    
    for count in process_counts:
        run_multiprocessing_download(pokemon_list, count, output_dir)

if __name__ == "__main__":
    # CRÍTICO: No Windows, o multiprocessing requer que o ponto de entrada
    # seja protegido por __name__ == "__main__". Sem isso, os processos
    # filhos importarão e executarão o script recursivamente, causando uma falha.
    main()
