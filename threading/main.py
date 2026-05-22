import os
import sys
import time
import threading
from queue import Queue

# Adiciona o diretório pai ao sys.path para permitir a importação de utils
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from utils.helpers import get_pokemon_list, get_pokemon_image_url, download_image

def process_pokemon_queue(pokemon_queue, output_dir, success_list):
    """
    Função de worker para threads. Ela continuamente puxa itens da fila
    até que a fila esteja vazia, processando cada Pokémon recuperado.
    """
    while not pokemon_queue.empty():
        try:
            # Obtém um Pokémon da fila sem bloquear indefinidamente
            pokemon = pokemon_queue.get_nowait()
        except Exception:
            break # A fila está vazia
            
        name = pokemon.get('name')
        url = pokemon.get('url')
        
        # 1. E/S de Rede: Busca detalhes
        image_url = get_pokemon_image_url(url)
        
        if image_url:
            filename = f"{name}.png"
            save_path = os.path.join(output_dir, filename)
            
            # 2. E/S de Rede e E/S de Disco: Baixa e salva
            if download_image(image_url, save_path):
                # Listas são thread-safe para append no CPython devido ao GIL
                success_list.append(name) 
                
        # Sinaliza que o item retirado da fila foi processado
        pokemon_queue.task_done()

def run_threading_download(pokemon_list, thread_count, output_dir):
    """
    Configura uma fila e executa o processo de download usando um número
    específico de threads concorrentes.
    """
    print(f"\n--- Running with {thread_count} threads ---")
    
    # Uma Queue é uma estrutura de dados thread-safe. Nós a usamos para distribuir
    # o trabalho entre nossas múltiplas threads de forma segura.
    pokemon_queue = Queue()
    
    # Popula a fila com todos os 100 Pokémon
    for pokemon in pokemon_list:
        pokemon_queue.put(pokemon)
        
    success_list = []
    threads = []
    
    start_time = time.time()
    
    # Cria e inicia o número especificado de threads
    for _ in range(thread_count):
        # Target é a função que a thread executará. Args são passados para essa função.
        t = threading.Thread(
            target=process_pokemon_queue, 
            args=(pokemon_queue, output_dir, success_list)
        )
        t.daemon = True # Threads daemon terminam quando o programa principal termina
        t.start()
        threads.append(t)
        
    # queue.join() bloqueia a thread principal e espera até que todos os itens
    # na fila tenham sido processados (ou seja, task_done() foi chamado para cada um).
    pokemon_queue.join()
    
    end_time = time.time()
    total_time = end_time - start_time
    
    print(f"Successfully downloaded {len(success_list)} images.")
    print(f"Execution time ({thread_count} threads): {total_time:.2f} seconds")

def main():
    print("Starting Threading Pokemon image download...")
    
    # Garante que o diretório de saída de threading exista
    output_dir = os.path.join("images", "threading")
    os.makedirs(output_dir, exist_ok=True)
    
    # Recuperamos a lista de Pokémon sequencialmente uma vez, pois é uma única requisição rápida.
    pokemon_list = get_pokemon_list(limit=100)
    
    if not pokemon_list:
        print("Failed to retrieve Pokemon list. Exiting.")
        return
        
    print(f"Successfully retrieved {len(pokemon_list)} Pokemon to process.")
    
    # Configura e executa as diferentes contagens de threads
    thread_counts = [2, 4, 8]
    
    for count in thread_counts:
        run_threading_download(pokemon_list, count, output_dir)

if __name__ == "__main__":
    main()
