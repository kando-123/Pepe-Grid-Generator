import argparse
import random
import os
import numpy as np
from PIL import Image, ImageOps, ImageDraw

def add_salt_and_pepper(image, amount=0.02):
    # image: obiekt PIL Image
    # amount: frakcja pikseli objęta szumem (0.02 = 2%)
    img_array = np.array(image)
    
    # Sól (białe piksele)
    num_salt = int(amount * image.size[0] * image.size[1] * 0.5)
    coords = [np.random.randint(0, i - 1, num_salt) for i in img_array.shape]
    img_array[tuple(coords)] = 255

    # Pieprz (czarne piksele)
    num_pepper = int(amount * image.size[0] * image.size[1] * 0.5)
    coords = [np.random.randint(0, i - 1, num_pepper) for i in img_array.shape]
    img_array[tuple(coords)] = 0
    
    return Image.fromarray(img_array)

def create_pepe_grid():
    # 1. Konfiguracja argumentów wiersza poleceń
    parser = argparse.ArgumentParser(description="Generator siatki Pepe w skali szarości.")
    parser.add_argument("-rows", type=int, default=5, help="Liczba wierszy (domyślnie: 5)")
    parser.add_argument("-cols", type=int, default=7, help="Liczba kolumn (domyślnie: 5)")
    parser.add_argument("-width", type=int, default=1120, help="Szerokość obrazu w px (domyślnie: 1120)")
    parser.add_argument("-height", type=int, default=800, help="Wysokość obrazu w px (domyślnie: 800)")
    parser.add_argument("-part", type=float, default=0.5, help="Procent zapełnienia siatki (0-1, domyślnie: 0.5)")
    parser.add_argument("-input", type=str, default="pepe.png", help="Ścieżka do pliku z Pepe")
    parser.add_argument("-output", type=str, default="result.png", help="Nazwa pliku wynikowego")
    parser.add_argument("-line", type=int, default=0, help="Grubość linii siatki w px (domyślnie: 0)")
    parser.add_argument("-margin", type=float, default=0.1, help="Margines obrazka w komórce (mniej niż 0.5, domyślnie 0.1")
    parser.add_argument("-salt_pepper", type=float, default=0, help="Szum sól i pieprz (0-1, domyślnie: 0")

    args = parser.parse_args()

    # 2. Ładowanie i przygotowanie zasobu bazowego
    if not os.path.exists(args.input):
        print(f"Błąd: Nie znaleziono pliku {args.input}. Umieść obrazek w folderze programu.")
        return

    # Otwarcie obrazu i konwersja na skalę szarości (L - luminance)
    pepe_base = Image.open(args.input).convert('L')

    # 3. Obliczanie wymiarów komórki
    cell_w = args.width // args.cols
    cell_h = args.height // args.rows
    
    margin_w = int(cell_w * args.margin)
    margin_h = int(cell_h * args.margin)
    target_w = cell_w - margin_w
    target_h = cell_h - margin_h

    # Skalowanie Pepe do rozmiaru komórki (z zachowaniem proporcji lub dopasowaniem)
    pepe_resized = ImageOps.fit(pepe_base, (target_w, target_h), Image.Resampling.LANCZOS)

    # 4. Tworzenie płótna wynikowego
    bg_data = np.random.randint(128 - 20, 128 + 20, (args.height, args.width), dtype=np.uint8)
    canvas = Image.fromarray(bg_data, mode='L')

    # 5. Generowanie siatki
    for row in range(args.rows):
        for col in range(args.cols):
            # Decyzja o umieszczeniu obrazka na podstawie parametru -p
            if random.random() < args.part:
                x_offset = col * cell_w + random.randint(0, margin_w)
                y_offset = row * cell_h + random.randint(0, margin_h)
                canvas.paste(pepe_resized, (x_offset, y_offset))

    # Sprawdzenie, czy użytkownik zażyczył sobie rysowania linii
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

    # 6. Zapis i podsumowanie
    if (args.salt_pepper):
        canvas = add_salt_and_pepper(canvas, amount=args.salt_pepper)
    canvas.save(args.output)
    print(f"Obraz wygenerowany pomyślnie: {args.output}")
    print(f"Parametry: Siatka {args.rows}x{args.cols}, Rozdzielczość {args.width}x{args.height}, Zapełnienie {args.part}%")

if __name__ == "__main__":
    create_pepe_grid()
