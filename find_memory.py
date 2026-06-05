import pkgutil
import importlib
import langchain
import langchain_community

packages = [langchain, langchain_community]

try:
    import langchain_classic
    packages.append(langchain_classic)
except ImportError:
    pass

for p in packages:
    print(f"Scanning {p.__name__}...")
    for _, name, _ in pkgutil.walk_packages(p.__path__, p.__name__ + '.'):
        try:
            m = importlib.import_module(name)
            if hasattr(m, 'ConversationBufferWindowMemory'):
                print(f"FOUND: ConversationBufferWindowMemory in {name}")
        except Exception:
            pass
