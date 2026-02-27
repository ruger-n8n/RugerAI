import os

def calculate_remaining_disk_space(path):
    try:
        total_space = os.disk_usage(path).total
        used_space = os.disk_usage(path).used
        remaining_space = total_space - used_space
        print(f"Remaining disk space for {path}: {remaining_space} bytes")
    except Exception as e:
        print(f"Error calculating remaining disk space for {path}: {e}")

# Example usage:
calculate_remaining_disk_space('/')  # Replace '/' with the path you want to check