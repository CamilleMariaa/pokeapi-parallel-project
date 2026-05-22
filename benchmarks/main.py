import os
import sys
import time
import concurrent.futures
import multiprocessing
from queue import Queue
import threading

# Adiciona o diretório pai ao sys.path para permitir a importação de utils
base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.append(base_dir)

from utils.helpers import get_pokemon_list, get_pokemon_image_url, download_image
from benchmarks.benchmark_utils import save_to_csv, generate_charts

# --- Funções de Worker do Benchmark ---

def process_single_pokemon_mp(args):
    pokemon, output_dir = args
    name = pokemon.get('name')
    url = pokemon.get('url')
    image_url = get_pokemon_image_url(url)
    if image_url:
        filename = f"{name}.png"
        save_path = os.path.join(output_dir, filename)
        if download_image(image_url, save_path):
            return name
    return None

def process_pokemon_queue(pokemon_queue, output_dir, success_list):
    while not pokemon_queue.empty():
        try:
            pokemon = pokemon_queue.get_nowait()
        except Exception:
            break
        name = pokemon.get('name')
        url = pokemon.get('url')
        image_url = get_pokemon_image_url(url)
        if image_url:
            filename = f"{name}.png"
            save_path = os.path.join(output_dir, filename)
            if download_image(image_url, save_path):
                success_list.append(name)
        pokemon_queue.task_done()

def process_single_pokemon_futures(pokemon, output_dir):
    name = pokemon.get('name')
    url = pokemon.get('url')
    image_url = get_pokemon_image_url(url)
    if image_url:
        filename = f"{name}.png"
        save_path = os.path.join(output_dir, filename)
        if download_image(image_url, save_path):
            return name
    return None

# --- Executores do Benchmark ---

def benchmark_sequential(pokemon_list, output_dir):
    start = time.time()
    for pokemon in pokemon_list:
        name = pokemon.get('name')
        url = pokemon.get('url')
        image_url = get_pokemon_image_url(url)
        if image_url:
            filename = f"{name}.png"
            save_path = os.path.join(output_dir, filename)
            download_image(image_url, save_path)
    return time.time() - start

def benchmark_threading(pokemon_list, workers, output_dir):
    start = time.time()
    pokemon_queue = Queue()
    for pokemon in pokemon_list:
        pokemon_queue.put(pokemon)
    success_list = []
    threads = []
    for _ in range(workers):
        t = threading.Thread(target=process_pokemon_queue, args=(pokemon_queue, output_dir, success_list))
        t.daemon = True
        t.start()
        threads.append(t)
    pokemon_queue.join()
    return time.time() - start

def benchmark_futures(pokemon_list, workers, output_dir):
    start = time.time()
    with concurrent.futures.ThreadPoolExecutor(max_workers=workers) as executor:
        future_to_pokemon = {
            executor.submit(process_single_pokemon_futures, pokemon, output_dir): pokemon
            for pokemon in pokemon_list
        }
        for future in concurrent.futures.as_completed(future_to_pokemon):
            try:
                future.result() 
            except Exception:
                pass
    return time.time() - start

def benchmark_multiprocessing(pokemon_list, workers, output_dir):
    start = time.time()
    map_args = [(pokemon, output_dir) for pokemon in pokemon_list]
    with multiprocessing.Pool(processes=workers) as pool:
        results = pool.map(process_single_pokemon_mp, map_args)
    return time.time() - start

def run_benchmarks(func, iterations, *args):
    total_time = 0
    for i in range(iterations):
        elapsed = func(*args)
        total_time += elapsed
    return total_time / iterations

def main():
    print("Starting Automated Benchmark System...")
    
    benchmarks_dir = os.path.dirname(os.path.abspath(__file__))
    images_dir = os.path.join(base_dir, "images", "benchmarks")
    os.makedirs(images_dir, exist_ok=True)
    
    limits = [100, 500, 1000]
    iterations = 10
    worker_configs = [2, 4, 8]
    
    results = []
    
    for limit in limits:
        print(f"\n{'='*40}")
        print(f"Benchmarking with limit={limit} Pokemon ({iterations} iterations each)")
        print(f"{'='*40}")
        
        # Buscamos a lista apenas uma vez por limite para não incluir o endpoint de listagem da API no benchmark
        pokemon_list = get_pokemon_list(limit=limit)
        if not pokemon_list:
            print("Failed to fetch pokemon list. Skipping...")
            continue
            
        # 1. Sequencial
        print(f"\n--- Sequential ---")
        avg_time = run_benchmarks(benchmark_sequential, iterations, pokemon_list, images_dir)
        print(f"Sequential avg execution time: {avg_time:.2f} seconds")
        results.append({
            'approach': 'sequential',
            'limit': limit,
            'workers': None,
            'avg_time': avg_time
        })
        
        # 2. Threading
        for w in worker_configs:
            print(f"\n--- Threading ({w} threads) ---")
            avg_time = run_benchmarks(benchmark_threading, iterations, pokemon_list, w, images_dir)
            print(f"Threading ({w}) avg execution time: {avg_time:.2f} seconds")
            results.append({
                'approach': 'threading',
                'limit': limit,
                'workers': w,
                'avg_time': avg_time
            })
            
        # 3. Futures (Concurrent.futures ThreadPoolExecutor)
        for w in worker_configs:
            print(f"\n--- Futures ({w} workers) ---")
            avg_time = run_benchmarks(benchmark_futures, iterations, pokemon_list, w, images_dir)
            print(f"Futures ({w}) avg execution time: {avg_time:.2f} seconds")
            results.append({
                'approach': 'futures',
                'limit': limit,
                'workers': w,
                'avg_time': avg_time
            })
            
        # 4. Multiprocessing
        for w in worker_configs:
            print(f"\n--- Multiprocessing ({w} processes) ---")
            avg_time = run_benchmarks(benchmark_multiprocessing, iterations, pokemon_list, w, images_dir)
            print(f"Multiprocessing ({w}) avg execution time: {avg_time:.2f} seconds")
            results.append({
                'approach': 'multiprocessing',
                'limit': limit,
                'workers': w,
                'avg_time': avg_time
            })
            
    # Salva os resultados
    csv_path = os.path.join(benchmarks_dir, "results.csv")
    save_to_csv(results, csv_path)
    print(f"\nResults saved to {csv_path}")
    
    # Gera os gráficos
    generate_charts(results, benchmarks_dir)
    print(f"Charts generated in {benchmarks_dir}")

if __name__ == "__main__":
    main()
