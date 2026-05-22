import csv
import os
import matplotlib.pyplot as plt

def save_to_csv(data, filepath):
    if not data:
        return
    keys = data[0].keys()
    with open(filepath, 'w', newline='') as output_file:
        dict_writer = csv.DictWriter(output_file, fieldnames=keys)
        dict_writer.writeheader()
        dict_writer.writerows(data)

def generate_charts(data, output_dir):
    _generate_scaling_chart(data, 'sequential', output_dir)
    _generate_scaling_chart(data, 'threading', output_dir)
    _generate_scaling_chart(data, 'futures', output_dir)
    _generate_scaling_chart(data, 'multiprocessing', output_dir)
    
def _generate_scaling_chart(data, approach_name, output_dir):
    filtered_data = [d for d in data if d['approach'] == approach_name]
    if not filtered_data:
        return
        
    limits = sorted(list(set(d['limit'] for d in filtered_data)))
    workers = sorted(list(set(d['workers'] for d in filtered_data if d['workers'] is not None)))
    
    plt.figure(figsize=(10, 6))
    
    if approach_name == 'sequential':
        times = []
        for limit in limits:
            entry = next((d for d in filtered_data if d['limit'] == limit), None)
            times.append(entry['avg_time'] if entry else 0)
        plt.plot(limits, times, marker='x', linestyle='--', label='Sequential', color='red')
    else:
        for worker in workers:
            times = []
            for limit in limits:
                entry = next((d for d in filtered_data if d['limit'] == limit and d['workers'] == worker), None)
                times.append(entry['avg_time'] if entry else 0)
            
            plt.plot(limits, times, marker='o', label=f'{worker} workers/threads')
        
    plt.title(f'{approach_name.capitalize()} Performance Scaling')
    plt.xlabel('Number of Pokemon')
    plt.ylabel('Average Execution Time (s)')
    plt.legend()
    plt.grid(True)
    plt.tight_layout()
    
    plt.savefig(os.path.join(output_dir, f'{approach_name}_chart.png'))
    plt.close()
