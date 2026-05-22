import os
import requests
import logging

# Configura o registro (logging) básico para tratamento de erros
logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s')

def get_pokemon_list(limit: int = 100) -> list:
    """
    Busca uma lista de Pokémon da PokeAPI.
    
    Args:
        limit (int): O número de Pokémon a serem buscados. O padrão é 100.
        
    Returns:
        list: Uma lista de dicionários contendo o 'name' e a 'url' de cada Pokémon.
    """
    url = f"https://pokeapi.co/api/v2/pokemon?limit={limit}"
    try:
        response = requests.get(url)
        response.raise_for_status()  # Lança uma exceção para erros HTTP
        data = response.json()
        return data.get('results', [])
    except requests.exceptions.RequestException as e:
        logging.error(f"Failed to fetch Pokemon list: {e}")
        return []

def get_pokemon_image_url(pokemon_url: str) -> str:
    """
    Busca os detalhes de um Pokémon específico para recuperar a URL de sua imagem.
    
    Args:
        pokemon_url (str): A URL do endpoint da API do Pokémon específico.
        
    Returns:
        str: A URL do sprite padrão frontal ('front_default') do Pokémon, ou None se não encontrado/erro.
    """
    try:
        response = requests.get(pokemon_url)
        response.raise_for_status()
        data = response.json()
        
        # Acessa sprites.front_default conforme os requisitos
        sprites = data.get('sprites', {})
        image_url = sprites.get('front_default')
        return image_url
    except requests.exceptions.RequestException as e:
        logging.error(f"Failed to fetch details for {pokemon_url}: {e}")
        return None

def download_image(image_url: str, save_path: str) -> bool:
    """
    Baixa uma imagem de uma URL e a salva no caminho especificado.
    
    Args:
        image_url (str): A URL da imagem para baixar.
        save_path (str): O caminho de arquivo local onde a imagem será salva.
        
    Returns:
        bool: True se o download e o salvamento foram bem-sucedidos, False caso contrário.
    """
    if not image_url:
        return False
        
    try:
        response = requests.get(image_url, stream=True)
        response.raise_for_status()
        
        # Abre o arquivo no modo de escrita binária e salva o conteúdo
        with open(save_path, 'wb') as file:
            for chunk in response.iter_content(chunk_size=8192):
                file.write(chunk)
        return True
    except requests.exceptions.RequestException as e:
        logging.error(f"Failed to download image from {image_url}: {e}")
        return False
    except IOError as e:
        logging.error(f"Failed to save image to {save_path}: {e}")
        return False
