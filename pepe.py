import argparse
import os
import random
import numpy as np
import json
import csv
from PIL import Image, ImageOps, ImageDraw

def get_args():
    parser = argparse.ArgumentParser("Pepe Generator")
    parser.add_argument("-rows", type=int, default=10, help="Liczba wierszy (dom. 10)")
    parser.add_argument("-cols", type=int, default=10, help="Liczba kolumn (dom. 10)")
    parser.add_argument("-height", type=int, default=1000, help="Wysokość obrazka w pikselach (dom. 1000)")
    parser.add_argument("-width", type=int, default=1000, help="Wysokość obrazka w pikselach (dom. 1000)")
    parser.add_argument("-in_main", type=str, default="pepe.png", help="Ścieżka do głównego obrazka")
    parser.add_argument("-in_others", type=str, default=None, help="Ścieżka do folderu z innymi obrazkami")
    parser.add_argument("-frac_main", type=float, default=0.5, help="Ułamek siatki zajęty przez główny obrazek (dom. 0.5)")
    parser.add_argument("-frac_others", type=float, default=0.0, help="Ułamek siatki zajęty przez obrazki z folderu (dom. 0.0)")
    parser.add_argument("-out_image", type=str, default="image.png", help="Ścieżka do wynikowego obrazka")
    parser.add_argument("-out_matrix", type=str, default="matrix.png", help="Ścieżka do wynikowej macierzy")
    parser.add_argument("-line", type=int, default=0, help="Grubość linii (dom. 0)")
    parser.add_argument("-margin", type=float, default=0.1, help="Margines w komórce (dom. 0.1)")
    parser.add_argument("-salt_pepper", type=float, default=0, help="Ilość szumu sól i pieprz, ułamek (dom. 0)")
    
    args = parser.parse_args()
    
    if args.rows <= 0 or args.cols <= 0 or args.height <= 0 or args.width <= 0:
        raise Exception("Wymiary siatki i obrazka muszą być dodatnie.")
    if (p := args.frac_main) <= 0 or (q := args.frac_others) < 0 or p < q or p + q > 1:
        raise Exception("Prawdopodobieństwo wylosowania obrazka głównego musi być dodatnie, " +
                        "prawdopodobieństwo wylosowania obrazka pobocznego musi być nieujemne i mniejsze niż głównego " +
                        "oraz oba prawdopodobieństwa muszą się sumować co najwyżej do 1.")
    if (m := args.margin) < 0 or m >= 1:
        raise Exception("Margines wewnątrz komórki musi być w [0, 1).")
    
    if args.salt_pepper < 0 or args.salt_pepper >= 1:
        raise Exception("Sól i pieprz musi być w [0, 1).")
    
    return args

# Wczytuje obraz główny oraz listę obrazów z podanego folderu.
# 
# Args:
#     sciezka_obrazu (str): Ścieżka do pliku graficznego.
#     sciezka_folderu (str, optional): Ścieżka do katalogu z obrazami.
#     
# Returns:
#     tuple: (obiekt Image, lista obiektów Image)
#     
# Raises:
#     FileNotFoundError: Jeśli obraz główny nie istnieje.
#     UnidentifiedImageError: Jeśli pliku nie da się zinterpretować jako obraz.
def load_images(path_main, path_dir=None):
    
    # 1. Próba wczytania obrazu głównego
    try:
        main_image = Image.open(path_main)
        # Wymuszenie wczytania danych, aby upewnić się, że plik jest poprawny
        main_image.load()
    except (FileNotFoundError, OSError, Exception) as e:
        raise Exception(f"Błąd krytyczny: Nie można wczytać obrazu głównego z {path_main}. Szczegóły: {e}")

    image_list = []

    # 2. Przetwarzanie folderu (jeśli ścieżka nie jest None i istnieje)
    if path_dir is not None and os.path.isdir(path_dir):
        for file_name in os.listdir(path_dir):
            full_path = os.path.join(path_dir, file_name)
            
            # Sprawdzenie, czy to plik (nie podfolder)
            if os.path.isfile(full_path):
                try:
                    img = Image.open(full_path)
                    img.load()
                    image_list.append(img)
                except Exception:
                    # Pomijamy pliki, które nie są obrazami
                    continue
                    
    return (main_image, image_list)

def make_canvas(height, width, mean = 128, deviation = 32):
    bg_data = np.random.randint(mean - deviation, mean + deviation, (height, width), dtype=np.uint8)
    return Image.fromarray(bg_data, mode='L')

def add_salt_and_pepper(image, amount):
    img_array = np.array(image)
    h, w, c = img_array.shape
    half_count = int(amount * w * h * 0.5)
    
    for _ in range(half_count):
        # Sól (Biały) - modyfikujemy tylko kanały RGB (indeksy 0,1,2)
        y, x = random.randint(0, h-1), random.randint(0, w-1)
        img_array[y, x, :3] = 255 
        
        # Pieprz (Czarny)
        y, x = random.randint(0, h-1), random.randint(0, w-1)
        img_array[y, x, :3] = 0
    
    return Image.fromarray(img_array, mode='RGBA')

# Zapisuje macierz do pliku, dobierając format na podstawie rozszerzenia.
# 
# Args:
#     matrix (list of lists): Macierz do zapisu.
#     file_path (str): Ścieżka do pliku (np. 'dane.json' lub 'dane.csv').
def save_matrix_to_file(matrix, file_path):
    # Pobranie rozszerzenia pliku i zamiana na małe litery
    _, extension = os.path.splitext(file_path)
    extension = extension.lower()

    if extension == '.json':
        try:
            with open(file_path, 'w', encoding='utf-8') as f:
                # indent=4 zapewnia "ładny" format z wcięciami i nowymi liniami
                json.dump(matrix, f, indent=4, ensure_ascii=False)
            print(f"Pomyślnie zapisano macierz jako JSON: {file_path}")
        except Exception as e:
            print(f"Błąd podczas zapisu JSON: {e}")

    elif extension == '.csv':
        try:
            with open(file_path, 'w', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                writer.writerows(matrix)
            print(f"Pomyślnie zapisano macierz jako CSV: {file_path}")
        except Exception as e:
            print(f"Błąd podczas zapisu CSV: {e}")

    else:
        print(f"Nieobsługiwane rozszerzenie pliku: {extension}. Użyj .json lub .csv")

def generate_grid():
    
    # Pobierz argumenty
    args = get_args()
    
    # Wczytaj obrazki
    main_image, other_images = load_images(args.in_main, args.in_others)
    
    # Oblicz wymiary
    cell_w = args.width // args.cols
    cell_h = args.height // args.rows
    margin_w = int(cell_w * args.margin)
    margin_h = int(cell_h * args.margin)
    image_w = cell_w - margin_w
    image_h = cell_h - margin_h
    
    # Przeskaluj obrazki
    main_image = ImageOps.fit(main_image, (image_w, image_h), Image.Resampling.LANCZOS)
    for i in range(len(other_images)):
        other_images[i] = ImageOps.fit(other_images[i], (image_w, image_h), Image.Resampling.LANCZOS)
    
    # Stwórz płótno
    canvas = make_canvas(args.height, args.width).convert('RGBA')
    
    def to_one_based_index(zero_based_index):
        return zero_based_index + 1
    
    def to_zero_based_index(one_based_index):
        return one_based_index - 1
    
    # Rozmieść
    size = args.rows * args.cols
    count_main = int(args.frac_main * size)
    count_others = int(args.frac_others * size)
    matrix = [[0 for _ in range(args.cols)] for _ in range(args.rows)]   # 0 = brak obrazka
    free_coords = [(r, c) for r in range(args.rows) for c in range(args.cols)]
    for _ in range(count_main):
        idx = random.randrange(len(free_coords))
        r, c = free_coords.pop(idx)
        matrix[r][c] = 1   # 1 = główny obrazek
    for _ in range(count_others):
        idx = random.randrange(len(free_coords))
        r, c = free_coords.pop(idx)
        matrix[r][c] = -to_one_based_index(random.randrange(len(other_images))) # indeks na minusie (0 -> -1, 1 -> -2...)
    
    # Umieść obrazki na płótnie
    for row in range(args.rows):
        for col in range(args.cols):
            value = matrix[row][col]
            if value > 0:
                x_offset = col * cell_w + random.randint(0, margin_w)
                y_offset = row * cell_h + random.randint(0, margin_h)
                try:    canvas.paste(main_image, (x_offset, y_offset), main_image)
                except: canvas.paste(main_image, (x_offset, y_offset))
            elif value < 0:
                index = to_zero_based_index(-value)
                image = other_images[index]
                x_offset = col * cell_w + random.randint(0, margin_w)
                y_offset = row * cell_h + random.randint(0, margin_h)
                try:    canvas.paste(image, (x_offset, y_offset), image)
                except: canvas.paste(image, (x_offset, y_offset))
                matrix[row][col] = 0   # Wyczyść do zapisu
    
    # Narysuj linie
    if args.line > 0:
        draw = ImageDraw.Draw(canvas)
        
        # Rysowanie linii pionowych
        for i in range(args.cols + 1):
            x = i * cell_w
            # Zapobieganie rysowaniu poza krawędź obrazu
            x = min(x, args.width - 1) if i == args.cols else x
            draw.line([(x, 0), (x, args.height)], fill=0, width=args.line)

        # Rysowanie linii poziomych
        for j in range(args.rows + 1):
            y = j * cell_h
            # Zapobieganie rysowaniu poza krawędź obrazu
            y = min(y, args.height - 1) if j == args.rows else y
            draw.line([(0, y), (args.width, y)], fill=0, width=args.line)
    
    # Dodaj szum
    if args.salt_pepper:
        canvas = add_salt_and_pepper(canvas, args.salt_pepper)
    
    canvas = canvas.convert('L')
    
    # Zapisz
    canvas.save(args.out_image)
    save_matrix_to_file(matrix, args.out_matrix)

generate_grid()
