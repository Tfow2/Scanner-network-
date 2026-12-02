print('--- Vérification de l\'installation de Nmap (outil système) ---')
!which nmap
!nmap --version

print('\n--- Vérification de l\'importation du module python-nmap ---')
try:
    import nmap
    print('Le module python-nmap a été importé avec succès.')
    # Test d'une fonctionnalité simple du module nmap
    scanner = nmap.PortScanner()
    print('nmap.PortScanner() a été instancié avec succès.')
except ImportError:
    print('Erreur : Le module python-nmap n\'a pas pu être importé.')
except Exception as e:
    print(f'Une erreur inattendue est survenue lors de l\'utilisation de python-nmap : {e}')
