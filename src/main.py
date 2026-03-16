from pathlib import Path

from compressor import compress_one
from config import INPUT_DIR, OUTPUT_DIR, REPORT_FILE
from duplicates import group_exact_duplicates
from report import build_report, save_report
from scanner import scan_images


def print_header() -> None:
    print("=" * 60)
    print("IMAGE shrink")
    print("=" * 60)


def main() -> None:
    print_header()

    INPUT_DIR.mkdir(parents=True, exist_ok=True)
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    print(f"[1/4] Escaneando imagens em: {INPUT_DIR}")
    images = scan_images(INPUT_DIR)

    if not images:
        print("Nenhuma imagem encontrada na pasta input/")
        print("Adicione arquivos .jpg, .jpeg, .png ou .webp e rode novamente.")
        return

    print(f"Imagens encontradas: {len(images)}")

    print("[2/4] Agrupando duplicadas exatas...")
    duplicate_groups = group_exact_duplicates(images)
    print(f"Grupos de duplicadas encontrados: {len(duplicate_groups)}")

    print("[3/4] Comprimindo imagens...")
    compression_results = []
    input_root = Path(INPUT_DIR)

    for idx, image_info in enumerate(images, start=1):
        result = compress_one(image_info, input_root)
        compression_results.append(result)
        print(f"{idx:03d}/{len(images):03d} - {image_info['name']} -> {result['status']}")

    print("[4/4] Gerando relatório...")
    report = build_report(images, duplicate_groups, compression_results)
    save_report(report, REPORT_FILE)

    summary = report["summary"]
    print("-" * 60)
    print(f"Total de imagens:       {summary['total_images']}")
    print(f"Comprimidas:            {summary['compressed_count']}")
    print(f"Ignoradas:              {summary['skipped_count']}")
    print(f"Erros:                  {summary['error_count']}")
    print(f"Tamanho original (MB):  {summary['total_original_mb']}")
    print(f"Tamanho final (MB):     {summary['total_compressed_mb']}")
    print(f"Espaço liberado (MB):   {summary['total_saved_mb']}")
    print(f"Relatório salvo em:     {REPORT_FILE}")
    print("-" * 60)


if __name__ == "__main__":
    main()