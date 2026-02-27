import platform

def get_system_info():
    hostname = platform.node()
    processor = platform.processor()
    windows_version = platform.win32_ver()[0]
    
    return hostname, processor, windows_version

if __name__ == "__main__":
    info = get_system_info()
    print("🌟 System Information 🌟")
    for item in info:
        print(f"- {item}")